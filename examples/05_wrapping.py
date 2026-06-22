"""05_wrapping — 自动换行演示."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
print(f"Using font: {font}")

# -- Table A: English long text --
data_a = [
    ["Short", "Medium length text", "Very long text that will wrap " * 4],
    ["A", "B", "C"],
]

img_a = (
    PilTable(data_a)
    .set_col_widths([60, 140, 200])
    .set_font(font, size=13)
    .set_style(padding=6, text_align="left")
    .render()
)

# -- Table B: Chinese long text --
data_b = [
    [
        "短文本",
        "中等长度文本",
        "这是一段很长的中文文本用于测试自动换行功能在包含中文字符时的表现效果",
    ],
    ["测试", "换行", "正常"],
]

img_b = (
    PilTable(data_b)
    .set_col_widths([80, 150, 220])
    .set_font(font, size=13)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#F0F0F0"))
    .set_style(padding=6, text_align="left")
    .render()
)

out_dir = os.path.dirname(__file__)
img_a.save(os.path.join(out_dir, "output_wrapping_english.png"))
img_b.save(os.path.join(out_dir, "output_wrapping_chinese.png"))
print("Saved: output_wrapping_english.png, output_wrapping_chinese.png")
