"""03_chinese — 中文表格：复杂表头 + colspan/rowspan."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
assert font is not None, "No Chinese font found!"
print(f"Using font: {font}")

# 课程表
data = [
    [("课程表", 1, 5)],
    ["时间", ("周一", 1, 2), None, ("周三", 1, 2), None],
    [None, "上午", "下午", "上午", "下午"],
    [("上午\n8:00-12:00", 2, 1), "数学", "英语", "语文", "物理"],
    [None, "英语", "体育", "数学", "化学"],
    [("下午\n14:00-18:00", 2, 1), "物理", "语文", "英语", "数学"],
    [None, "体育", "数学", "物理", "语文"],
]

header_style = CellStyle(bold=True, bg_color="#F5F5F5")

img = (
    PilTable(data)
    .set_col_widths([130, 70, 70, 70, 70])
    .set_font(font, size=14)
    .set_header_row(1, style=header_style)
    .set_style(border_color="#333333", padding=6, text_align="center")
    .render()
)

out = os.path.join(os.path.dirname(__file__), "output_chinese.png")
img.save(out)
print(f"Saved: {out}")
