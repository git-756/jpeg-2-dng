# JPEG to Linear DNG Converter (with EXIF & XMP Support)
Ubuntu (Linux) 環境で、大量の JPEG ファイルをドラッグ＆ドロップで一括して DNG（Linear DNG）形式に変換する PySide6 製の GUI アプリケーションです。
最大の特徴として、元の JPEG が保持しているカメラ機種（Nikon Z6 III 等）、レンズ情報、撮影設定（シャッタースピード、F値、ISO、焦点距離）、そして Adobe Lightroom Classic 等で編集・調整・トリミングした現像履歴（XMPメタデータ）を完全に維持したまま DNG へ引き継ぐことができます。

## ✨ 特徴
- 直感的な GUI: PySide6 を採用し、ファイルやフォルダのドラッグ＆ドロップによる一括登録に対応。
- メタデータの完全引き継ぎ: 信頼性の高い ExifTool を内部プロセスで呼び出すため、各メーカー独自の「メーカーノート」や Lightroom の「編集パラメータ（調整スライダー位置、クロップ情報など）」もそのままコピーされます。
- 非同期処理 (QThread): バックグラウンドスレッドで変換を行うため、大量の画像を一括処理している間も GUI がフリーズしません。
- 100% Linux ネイティブ動作: Wine などの Windows 互換レイヤーを一切使用せず、Ubuntu 環境で直接・高速に動作します。
  
## 🛠️ 動作環境 (Prerequisites)
### 1. システム依存（ExifTool）
メタデータの正確なコピー（および DNG 構造へのマッピング）を行うため、システムに ExifTool がインストールされている必要があります。Ubuntu 環境では、以下のコマンドで簡単にインストールできます：
```
sudo apt update
sudo apt install exiftool
```

### 2. Python 環境とライブラリ
モダンなパッケージマネージャーである uv を使用した環境構築を推奨しています。
主要な依存ライブラリ:
- `PySide6` (GUI フレームワーク)
- `pillow` (JPEG データのデコード)
- `tifffile` (TIFF/DNG コンテナの構築)
- `numpy` (画素データの配列処理)

## 🚀 使い方 (Usage)
### 1. クローンとセットアップ
uv を使用してプロジェクトをクローンし、依存関係を自動解決して実行します。
```
# リポジトリをクローン
git clone https://github.com/git-756/jpeg-2-dng.git

# ディレクトリ移動
cd jpeg-2-dng

# uvを使用した環境構築
uv sync

# uv を使用したアプリケーションの直接起動
uv run src/jpg_2_dng_app.py
```
(通常の pip を使用する場合は、pip install PySide6 pillow tifffile numpy を実行した後に python src/jpg_2_dng_app.py で起動してください)

### 2. アプリケーションの操作
1. アプリを起動後、変換したい JPEG ファイルをドロップエリア（点線枠）にドラッグ＆ドロップします（「ファイルを追加」ボタンからも複数選択可能です）。
2. リストにファイルが追加されたことを確認し、「DNGへ変換開始」をクリックします。
3. ダイアログが表示されるので、DNG ファイルを保存したいフォルダを選択します。
4. 変換が開始され、進捗バーが完了すると、保存先フォルダに同名の .dng ファイルが生成されます。

## 🔍 変換後の検証方法 (Verification)
生成された DNG ファイルの正しさと、メタデータが正しく引き継がれているかを検証するには、システムターミナルで exiftool を使用します。<br>
`exiftool path/to/output_file.dng`

### 主な確認ポイント
出力されたタグリストの中に、以下のようなオリジナルの情報が含まれているか確認してください：
- ファイルタイプ: File Type: DNG / MIME Type: image/x-adobe-dng
- 撮影機材: Make: NIKON CORPORATION / Camera Model Name: NIKON Z6_3 など使
- 用レンズ: Lens ID: NIKKOR Z 24-120mm f/4 S など
- 撮影パラメータ: Exposure Time (1/400)、F Number (6.3)、ISO (1600)、Focal Length (66.0 mm)
- 現像設定 (XMP): Highlights 2012、Shadows 2012 などのパラメータ、トリミング領域を示す Crop Left/Right/Top/Bottom
  
この状態になっていれば、Lightroom Classic にインポートした際、以前編集した「スライダーの調整位置」や「トリミング状態」が自動的に再現された状態で管理・再調整が可能になります。

## 📜 ライセンス (License)
このプロジェクトは MIT ライセンス のもとで公開されています。商用・個人利用を問わず、自由に変更・配布していただけます。詳細は [LICENSE](LICENSE) ファイルをご覧ください。