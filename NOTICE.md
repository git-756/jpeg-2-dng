# Notices for Third-Party Software
This project utilizes the following third-party libraries.
## PySide
This software uses PySide6, which is licensed under the GNU Lesser General Public License (LGPL) version 3.
- You can find a copy of the LGPL license here: https://opensource.org/license/lgpl-3-0/
- A Japanese translation is available here: https://licenses.opensource.jp/LGPL-3.0/LGPL-3.0.html

## Compliance with LGPL v3
- Dynamic Linking: This application dynamically imports PySide6 at runtime. Users can replace the PySide6 library with other compliant versions by modifying their local Python/virtual environment (e.g., using `pip` or `uv`).
- Source Code Availability: The full source code of this application is open and freely available on GitHub under the MIT License. No proprietary or closed-source modifications have been applied to the PySide6 library itself.

## Other Dependencies
For complete transparency, this project also dynamically links to the following permissive-licensed third-party libraries:
- Pillow: Licensed under the [HPND License](https://github.com/python-pillow/Pillow/blob/main/LICENSE) (Historical Permission Notice and Disclaimer).
- tifffile: Licensed under the [BSD 3-Clause License](https://github.com/cgohlke/tifffile/blob/master/LICENSE).
- numpy: Licensed under the [BSD 3-Clause License](https://github.com/numpy/numpy/blob/main/LICENSE.txt).