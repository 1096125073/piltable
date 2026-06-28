"""10_line_spacing — 多行文字行间距演示.

对比同一表格在不同行间距下的显示效果：
  - 左列: line_spacing=0 (紧凑)
  - 中列: line_spacing=8 (宽松)
  - 右列: line_spacing=16 (极宽松)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle

data = [
    ["line_spacing=0", "line_spacing=8", "line_spacing=16"],
    [
        "这是一段较长的中文文本\n用于测试行间距效果",
        "这是一段较长的中文文本\n用于测试行间距效果",
        "这是一段较长的中文文本\n用于测试行间距效果",
    ],
    [
        "Multi-line text demo\nwith line spacing control\nthree lines here",
        "Multi-line text demo\nwith line spacing control\nthree lines here",
        "Multi-line text demo\nwith line spacing control\nthree lines here",
    ],
]

img = (
    PilTable(data)
    .set_col_widths([200, 200, 200])
    .set_font(size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white", text_align="center"))
    .set_style(padding=8, text_align="left", border_color="#BDC3C7")
    .set_cell_style(1, 0, line_spacing=0)
    .set_cell_style(1, 1, line_spacing=8)
    .set_cell_style(1, 2, line_spacing=16)
    .set_cell_style(2, 0, line_spacing=0)
    .set_cell_style(2, 1, line_spacing=8)
    .set_cell_style(2, 2, line_spacing=16)
    .render()
)

out = os.path.join(os.path.dirname(__file__), "output_line_spacing.png")
img.save(out)
print(f"Saved: {out}")
