"""04_styling — 自定义样式：颜色、背景、边框、对齐."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
print(f"Using font: {font}")

# -- Table A: Dark header --
header_dark = CellStyle(
    bold=True,
    bg_color="#2C3E50",
    text_color="white",
    padding=10,
)
data_a = [
    ["Status", "Task", "Priority", "Assignee"],
    ["Done", "Design Review", "High", "Alice"],
    ["In Progress", "Frontend Impl.", "Medium", "Bob"],
    ["Pending", "Testing", "Low", "Charlie"],
    ["Done", "Documentation", "Low", "Diana"],
]

img_a = (
    PilTable(data_a)
    .set_col_widths([100, 160, 100, 120])
    .set_font(font, size=14)
    .set_header_row(1, style=header_dark)
    .set_style(border_color="#BDC3C7", border_width=1, padding=8)
    .render()
)

# -- Table B: Left-aligned, wider padding, no border --
data_b = [
    ["Item", "Description", "Price"],
    ["Widget A", "High quality aluminium widget", "$12.99"],
    ["Widget B", "Plastic variant with ergonomic design", "$8.49"],
    ["Widget C", "Premium titanium limited edition", "$29.99"],
]

img_b = (
    PilTable(data_b)
    .set_col_widths([120, 260, 100])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#EEEEEE"))
    .set_style(border_width=0, padding=10, text_align="left")
    .render()
)

# -- Table C: Alternating row colours (via per-cell style) --
# Note: PilTable doesn't yet support automatic alternating rows,
# but you can style specific cells. This table uses odd rows.
data_c = [
    ["#", "Fruit", "Color", "Price/kg"],
    [("1", 1, 1), "Apple", "Red", "$5"],
    [("2", 1, 1), "Banana", "Yellow", "$3"],
    [("3", 1, 1), "Grape", "Purple", "$8"],
    [("4", 1, 1), "Orange", "Orange", "$4"],
]

img_c = (
    PilTable(data_c)
    .set_col_widths([40, 120, 120, 100])
    .set_font(font, size=14)
    .set_header_row(
        1, style=CellStyle(bold=True, bg_color="#4CAF50", text_color="white")
    )
    .set_style(border_color="#81C784", border_width=1, padding=8, text_align="center")
    .render()
)

out_dir = os.path.dirname(__file__)
img_a.save(os.path.join(out_dir, "output_styling_dark.png"))
img_b.save(os.path.join(out_dir, "output_styling_left.png"))
img_c.save(os.path.join(out_dir, "output_styling_green.png"))
print(
    "Saved: output_styling_dark.png, output_styling_left.png, output_styling_green.png"
)
