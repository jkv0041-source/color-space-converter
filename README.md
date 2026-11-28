# Linear Algebra Color Space Converter
Converts RGB to YIQ, YCbCr and XYZ, and back.

## Languages
| Language | Files | Job |
|---|---|---|
| HTML | web/index.html | Page content |
| CSS | web/style.css | Design |
| JavaScript | web/script.js | Page controls, image conversion, downloads |
| Python | server.py, converter.py, main.py | Web server, color math, batch conversion |

## Run the website
    pip install -r requirements.txt
    python server.py
Open http://127.0.0.1:8000. On some systems, use `python3`.
The page shows "Color values calculated by: Python".
Uploaded images are converted by JavaScript in your browser.
If you open web/index.html directly, JavaScript calculates the color values too.

## Batch convert with Python
    python main.py
Reads PNG, JPG, BMP and CSV (columns name,r,g,b; values 0-255) from `input/`.
Writes results to `output/`.

## Tests
    python -m pytest

## The math
Each color is a vector: `new = M v` (YCbCr adds an offset).
The reverse uses the inverse matrix. XYZ first removes sRGB gamma, which is nonlinear.
