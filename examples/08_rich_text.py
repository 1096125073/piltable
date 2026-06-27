"""08_rich_text — 行内粗体：用 **xxx** 在单元格内实现部分文字加粗."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
print(f"Using font: {font}")


# ── 表格 A：基础行内粗体 ──────────────────────────────
data_a = [
    ["Format", "Example"],
    ["Bold at start", "**Important** notice"],
    ["Bold in middle", "This is **very** urgent"],
    ["Bold at end", "Read the **docs**"],
    ["Multiple bold", "**Error**: **disk** full"],
]

img_a = (
    PilTable(data_a)
    .set_col_widths([140, 260])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white"))
    .set_style(border_color="#BDC3C7", padding=8, text_align="left")
    .render()
)

out_a = os.path.join(os.path.dirname(__file__), "output_rich_basic.png")
img_a.save(out_a)
print(f"Saved: {out_a}")


# ── 表格 B：粗体 + 单元格样式叠加 ──────────────────────
data_b = [
    ["Item", "Description", "Price"],
    ["Laptop", "**15-inch**, 16GB RAM, 512GB SSD", "$1,299"],
    ["Mouse", "Wireless, **ergonomic** design", "$49"],
    ["Keyboard", "Mechanical **RGB** backlit", "$129"],
    ["Monitor", "**4K** **27-inch** IPS panel", "$499"],
]

img_b = (
    PilTable(data_b)
    .set_col_widths([100, 220, 100])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#E67E22", text_color="white", text_align="center"))
    .set_style(border_color="#D35400", padding=8, text_align="left")
    .set_cell_style(2, 2, text_color="#E67E22", bold=True)   # 价格高亮
    .set_cell_style(4, 2, text_color="#E67E22", bold=True)   # 价格高亮
    .render()
)

out_b = os.path.join(os.path.dirname(__file__), "output_rich_styled.png")
img_b.save(out_b)
print(f"Saved: {out_b}")


# ── 表格 C：中文行内粗体 ──────────────────────────────
data_c = [
    ["项目", "说明"],
    ["截止日期", "请在 **下周五** 前提交"],
    ["注意事项", "**务必** 检查所有配置项"],
    ["结果", "测试 **通过** —— 一切正常"],
]

img_c = (
    PilTable(data_c)
    .set_col_widths([120, 280])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#8E44AD", text_color="white"))
    .set_style(border_color="#8E44AD", padding=8, text_align="left")
    .render()
)

out_c = os.path.join(os.path.dirname(__file__), "output_rich_chinese.png")
img_c.save(out_c)
print(f"Saved: {out_c}")
