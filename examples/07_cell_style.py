"""07_cell_style — 单元格级样式：单独设置每个单元格的背景、文字颜色、字体等."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, Cell, auto_detect_chinese_font

font = auto_detect_chinese_font()
print(f"Using font: {font}")


# ── 表格 A：利用 set_cell_style 实现斑马纹（交替行背景） ─────────
data_a = [
    ["#", "Project", "Status", "Priority"],
    ["1", "Design Review", "Done", "High"],
    ["2", "Frontend Impl.", "In Progress", "Medium"],
    ["3", "Testing", "Pending", "Low"],
    ["4", "Documentation", "Done", "Low"],
]

img_a = (
    PilTable(data_a)
    .set_col_widths([40, 160, 130, 100])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white"))
    .set_style(border_color="#BDC3C7", padding=8, text_align="center")
    # 数据行斑马纹
    .set_cell_style(1, 0, bg_color="#EBF5FB").set_cell_style(1, 1, bg_color="#EBF5FB")
    .set_cell_style(1, 2, bg_color="#EBF5FB").set_cell_style(1, 3, bg_color="#EBF5FB")
    .set_cell_style(3, 0, bg_color="#EBF5FB").set_cell_style(3, 1, bg_color="#EBF5FB")
    .set_cell_style(3, 2, bg_color="#EBF5FB").set_cell_style(3, 3, bg_color="#EBF5FB")
    # 状态文字颜色：Done → 绿色，Pending → 红色，In Progress → 蓝色
    .set_cell_style(1, 2, text_color="#27AE60")    # Done → 绿
    .set_cell_style(2, 2, text_color="#2980B9")    # In Progress → 蓝
    .set_cell_style(3, 2, text_color="#E74C3C")    # Pending → 红
    .set_cell_style(4, 2, text_color="#27AE60")    # Done → 绿
    .render()
)

out_a = os.path.join(os.path.dirname(__file__), "output_cell_style_zebra.png")
img_a.save(out_a)
print(f"Saved: {out_a}")


# ── 表格 B：行内样式声明（2 元组语法） ──────────────────────────
# (value, CellStyle) 直接写在数据中，无需额外调用
data_b = [
    [
        ("Name", CellStyle(bold=True, bg_color="#3498DB", text_color="white")),
        ("Age", CellStyle(bold=True, bg_color="#3498DB", text_color="white")),
        ("Score", CellStyle(bold=True, bg_color="#3498DB", text_color="white")),
    ],
    ["Alice", 30, 95],
    [
        "Bob",
        25,
        (88, CellStyle(bg_color="#FFF9C4")),  # 高亮分数
    ],
    [
        "Charlie",
        35,
        (92, CellStyle(bg_color="#FFF9C4")),  # 高亮分数
    ],
]

img_b = (
    PilTable(data_b)
    .set_col_widths([120, 80, 100])
    .set_font(font, size=14)
    .set_style(border_color="#BDC3C7", padding=8, text_align="center")
    .set_cell_style(0, 0, text_align="left")  # 还可以链式叠加
    .render()
)

out_b = os.path.join(os.path.dirname(__file__), "output_cell_style_inline.png")
img_b.save(out_b)
print(f"Saved: {out_b}")


# ── 表格 C：合并单元格 + 单元格样式 ────────────────────────────
data_c = [
    [("Employee Info", 1, 4, CellStyle(bold=True, bg_color="#8E44AD", text_color="white"))],
    ["Name", "Department", "Position", "Salary"],
    [("Alice", 1, 1, CellStyle(bg_color="#F4ECF7")),
     "Engineering",
     "Developer",
     ("95K", CellStyle(bold=True))],
    [("Bob", 1, 1, CellStyle(bg_color="#F4ECF7")),
     "Marketing",
     "Designer",
     "82K"],
]

img_c = (
    PilTable(data_c)
    .set_col_widths([100, 130, 110, 80])
    .set_font(font, size=14)
    .set_header_row(2, style=CellStyle(bold=True, bg_color="#D5B8E8"))
    .set_style(border_color="#8E44AD", padding=8, text_align="center")
    .render()
)

out_c = os.path.join(os.path.dirname(__file__), "output_cell_style_merge.png")
img_c.save(out_c)
print(f"Saved: {out_c}")
