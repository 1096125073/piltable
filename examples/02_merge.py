"""02_merge — 合并单元格演示：colspan + rowspan."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
print(f"Using font: {font}")

# -- Table A: rowspan --
data_a = [
    [("Project Report", 1, 4)],
    ["Project", "Member", "Role", "Hours"],
    [("Alpha", 3, 1), "Alice", "PM", 120],
    [None, "Bob", "Dev", 160],
    [None, "Charlie", "QA", 80],
]

# -- Table B: colspan --
data_b = [
    [("Employee Info", 1, 4)],
    ["Name", "Department", "Position", "Salary"],
    ["Alice", "Engineering", "Developer", "95K"],
    ["Bob", "Marketing", "Designer", "82K"],
]

# -- Table C: mixed (rowspan + colspan) --
data_c = [
    [("Schedule", 1, 5)],
    ["Time", ("Room A", 1, 2), None, ("Room B", 1, 2), None],
    [None, "Session 1", "Session 2", "Session 1", "Session 2"],
    [("09:00-10:30", 2, 1), "Python", "Rust", "Go", "Java"],
    [None, "React", "Vue", "Docker", "K8s"],
]

header_style = CellStyle(bold=True, bg_color="#E0E0E0")

img_a = (
    PilTable(data_a)
    .set_col_widths([100, 100, 80, 80])
    .set_font(font, size=14)
    .set_header_row(1, style=header_style)
    .set_style(padding=8)
    .render()
)

img_b = (
    PilTable(data_b)
    .set_col_widths([100, 130, 110, 80])
    .set_font(font, size=14)
    .set_header_row(1, style=header_style)
    .set_style(padding=8)
    .render()
)

img_c = (
    PilTable(data_c)
    .set_col_widths([100, 80, 80, 80, 80])
    .set_font(font, size=14)
    .set_header_row(1, style=header_style)
    .set_style(padding=6, text_align="center")
    .render()
)

out_dir = os.path.dirname(__file__)
img_a.save(os.path.join(out_dir, "output_merge_rowspan.png"))
img_b.save(os.path.join(out_dir, "output_merge_colspan.png"))
img_c.save(os.path.join(out_dir, "output_merge_mixed.png"))
print(
    "Saved: output_merge_rowspan.png, output_merge_colspan.png, output_merge_mixed.png"
)
