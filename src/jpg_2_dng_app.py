import os
import sys
import subprocess
from PIL import Image
import numpy as np
import tifffile

from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QListWidget, QProgressBar, QMessageBox
)

# --- 1. バックグラウンドで変換処理を行うスレッド ---
class ConversionWorker(QThread):
    progress_signal = Signal(int, str)  # (現在のインデックス, 表示用メッセージ)
    finished_signal = Signal(int, int) # (成功数, 失敗数)

    def __init__(self, file_paths, output_dir):
        super().__init__()
        self.file_paths = file_paths
        self.output_dir = output_dir

    def run(self):
        success_count = 0
        fail_count = 0

        for i, file_path in enumerate(self.file_paths):
            if not os.path.exists(file_path):
                fail_count += 1
                continue

            try:
                base_name = os.path.basename(file_path)
                self.progress_signal.emit(i, f"処理中: {base_name}")

                # 出力ファイル名 (.dng) の決定
                file_id, _ = os.path.splitext(base_name)
                dng_path = os.path.join(self.output_dir, f"{file_id}.dng")

                # --- 1. 画像データの読み込みとDNGの書き出し ---
                with Image.open(file_path) as img:
                    img_array = np.array(img.convert('RGB'))

                with tifffile.TiffWriter(dng_path, imagej=False) as tiff:
                    extratags = [
                        (50706, 'B', 4, [1, 4, 0, 0], False),         # DNGVersion
                        (50708, 's', len("LinearDNG"), "LinearDNG", True) # UniqueCameraModel
                    ]
                    tiff.write(
                        img_array,
                        photometric='rgb',
                        planarconfig='contig',
                        extratags=extratags,
                        metadata=None
                    )

                # --- 2. ExifToolを使って元のJPEGからEXIFを完全コピー ---
                # -tagsFromFile : コピー元のファイルを指定
                # -overwrite_original : 元ファイルを上書き（ExifToolが作る _original のバックアップを作らない）
                cmd = [
                    "exiftool",
                    "-tagsFromFile", file_path,
                    "-all:all",
                    "-overwrite_original",
                    dng_path
                ]
                
                # ExifToolの実行
                result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                
                if result.returncode == 0:
                    success_count += 1
                else:
                    print(f"ExifToolエラー ({base_name}): {result.stderr}")
                    fail_count += 1

            except Exception as e:
                print(f"変換エラー ({base_name}): {e}")
                fail_count += 1

        # メインスレッドへ終了を通知
        self.finished_signal.emit(success_count, fail_count)


# --- 2. メインのGUIウィンドウ ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JPEG to Linear DNG Converter (ExifTool確定版)")
        self.resize(600, 450)
        self.file_list = []

        self.setAcceptDrops(True)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        self.drop_label = QLabel("ここにJPEGファイルをドラッグ＆ドロップ\nまたは「ファイルを追加」ボタンを押してください")
        self.drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                border-radius: 8px;
                background-color: #f9f9f9;
                color: #555;
                font-size: 14px;
                padding: 20px;
            }
        """)
        layout.addWidget(self.drop_label, stretch=1)

        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget, stretch=2)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("準備完了")
        layout.addWidget(self.status_label)

        btn_layout = QHBoxLayout()
        
        self.btn_add = QPushButton("ファイルを追加")
        self.btn_add.clicked.connect(self.open_file_dialog)
        btn_layout.addWidget(self.btn_add)

        self.btn_clear = QPushButton("リストをクリア")
        self.btn_clear.clicked.connect(self.clear_list)
        btn_layout.addWidget(self.btn_clear)

        self.btn_convert = QPushButton("DNGへ変換開始")
        self.btn_convert.setStyleSheet("background-color: #007acc; color: white; font-weight: bold;")
        self.btn_convert.clicked.connect(self.start_conversion)
        btn_layout.addWidget(self.btn_convert)

        layout.addLayout(btn_layout)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path.lower().endswith(('.jpg', '.jpeg')):
                if file_path not in self.file_list:
                    self.file_list.append(file_path)
                    self.list_widget.addItem(os.path.basename(file_path))
        self.update_status()

    def open_file_dialog(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "JPEGファイルを選択", "", "JPEG Images (*.jpg *.jpeg)"
        )
        for file_path in files:
            if file_path not in self.file_list:
                self.file_list.append(file_path)
                self.list_widget.addItem(os.path.basename(file_path))
        self.update_status()

    def clear_list(self):
        self.file_list.clear()
        self.list_widget.clear()
        self.progress_bar.setVisible(False)
        self.update_status()

    def update_status(self):
        self.status_label.setText(f"選択されたファイル: {len(self.file_list)} 件")

    def start_conversion(self):
        if not self.file_list:
            QMessageBox.warning(self, "警告", "変換するファイルが選択されていません。")
            return

        output_dir = QFileDialog.getExistingDirectory(self, "DNGファイルの保存先フォルダを選択")
        if not output_dir:
            return

        self.toggle_ui_enabled(False)
        self.progress_bar.setMaximum(len(self.file_list))
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)

        self.worker = ConversionWorker(self.file_list, output_dir)
        self.worker.progress_signal.connect(self.on_progress)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.start()

    @Slot(int, str)
    def on_progress(self, index, message):
        self.progress_bar.setValue(index + 1)
        self.status_label.setText(message)

    @Slot(int, int)
    def on_finished(self, success, fail):
        self.toggle_ui_enabled(True)
        self.progress_bar.setVisible(False)
        self.status_label.setText("処理完了")
        
        QMessageBox.information(
            self, "完了", 
            f"変換処理が完了しました。\n\n成功: {success} 件\n失敗: {fail} 件"
        )
        self.clear_list()

    def toggle_ui_enabled(self, enabled):
        self.btn_add.setEnabled(enabled)
        self.btn_clear.setEnabled(enabled)
        self.btn_convert.setEnabled(enabled)
        self.setAcceptDrops(enabled)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())