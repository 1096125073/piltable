"""01_basic — 基础表格：列宽、表头、标题行."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
print(f"Using font: {font}")

data = [
    ["Name", "Age", "City", "Score"],
    ["Alice", 30, "New York", 95],
    ["Bob", 25, "Los Angeles", 88],
    ["Charlie", 35, "Chicago", 92],
]

img = (
    PilTable(data)
    .set_col_widths([120, 60, 140, 80])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#D0D0D0"))
    .render()
)

out = os.path.join(os.path.dirname(__file__), "output_basic.png")
img.save(out)
print(f"Saved: {out}")
