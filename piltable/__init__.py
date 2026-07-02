"""PilTable — A PIL-based table drawing library.

Draws tables from 2D data with support for:
- Cell merging (rowspan / colspan)
- Text centering & alignment
- Custom column widths
- Bold & regular text
- Chinese font auto-detection
- Full style customisation (borders, backgrounds, padding, colours)

Typical usage::

    from piltable import PilTable

    data = [
        ["Name", "Age",  "City"],
        ["Alice", 30, "Beijing"],
        ["Bob",   25, "Shanghai"],
    ]

    PilTable(data) \\
        .set_col_widths([100, 60, 80]) \\
        .set_font("simhei.ttf", size=14) \\
        .set_style(border_color="gray", padding=8) \\
        .save("table.png")
"""

from .cell import Cell, parse_cell_data
from .font import FontManager, detect_font, ChineseFont, FontPreset
from .layout import Layout, compute_layout
from .renderer import render_table
from .style import CellStyle, TableStyle, ColorType
from .table import PilTable

__all__ = [
    "PilTable",
    "Cell",
    "CellStyle",
    "TableStyle",
    "Layout",
    "FontManager",
    "ChineseFont",
    "FontPreset",
    "detect_font",
    "parse_cell_data",
    "compute_layout",
    "render_table",
    "ColorType",
]
