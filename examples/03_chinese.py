"""03_chinese — 中文表格：复杂表头 + colspan/rowspan (成绩单示例)."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
assert font is not None, "No Chinese font found!"
print(f"Using font: {font}")

# README 中的成绩单案例
data = [
    [("成绩单", 1, 5)],
    ["姓名", ("第一学期", 1, 2), None, ("第二学期", 1, 2), None],
    [None, "语文", "数学", "语文", "数学"],
    [("张三", 2, 1), 92, 88, 85, 90],
    [None, 78, 95, 82, 87],
    ["李四", 88, 76, 91, 84],
]

img = (
    PilTable(data)
    .set_col_widths([80, 70, 70, 70, 70])
    .set_font(font, size=14)
    .set_header_row(2, style=CellStyle(bold=False, bg_color="#F0F0F0"))
    .set_style(border_color="#333", padding=8, text_align="center")
    .render()
)

out = os.path.join(os.path.dirname(__file__), "output_chinese.png")
img.save(out)
print(f"Saved: {out}")
