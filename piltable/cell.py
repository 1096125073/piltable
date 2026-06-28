"""Cell data model for PilTable."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from PIL import Image

from .style import CellStyle


@dataclass
class Cell:
    """Represents a single logical cell in the table grid.

    After layout resolution, each cell has a known render_rect
    (pixel coordinates of its bounding box).
    """

    value: str
    image: Optional["Image.Image"] = None
    rowspan: int = 1
    colspan: int = 1
    is_placeholder: bool = False
    style: Optional["CellStyle"] = None

    # Layout info — populated during rendering
    render_x: int = 0
    render_y: int = 0
    render_w: int = 0
    render_h: int = 0

    # Grid position after span expansion
    grid_row: int = 0
    grid_col: int = 0

    def __repr__(self) -> str:
        return (
            f"Cell({self.value!r}, "
            f"span=({self.rowspan},{self.colspan}), "
            f"placeholder={self.is_placeholder})"
        )


def parse_cell_data(raw: Any) -> Cell:
    """Parse a raw cell value from user input into a Cell object.

    Accepted formats:
      - Cell instance -> returned as-is
      - ``PIL.Image.Image`` -> Cell with embedded image
      - Plain value (str, int, float, etc.) -> Cell(value, 1, 1)
      - ``(value, CellStyle)`` -> Cell with per-cell style
      - ``(value, rowspan, colspan)`` -> Cell with explicit spans
      - ``(value, rowspan, colspan, CellStyle)`` -> merged cell with style
      - None -> placeholder Cell (occupied by a prior span)
    """
    if isinstance(raw, Cell):
        if not isinstance(raw.value, str):
            # Return a new Cell with string value instead of mutating the input
            return Cell(
                value=str(raw.value),
                rowspan=raw.rowspan,
                colspan=raw.colspan,
                is_placeholder=raw.is_placeholder,
                style=raw.style,
                image=raw.image,
                render_x=raw.render_x,
                render_y=raw.render_y,
                render_w=raw.render_w,
                render_h=raw.render_h,
                grid_row=raw.grid_row,
                grid_col=raw.grid_col,
            )
        return raw
    if isinstance(raw, Image.Image):
        return Cell(value="", image=raw)
    if raw is None:
        return Cell(value="", rowspan=1, colspan=1, is_placeholder=True)

    if isinstance(raw, (list, tuple)):
        if len(raw) == 2:
            value, style = raw
            if isinstance(style, CellStyle):
                return Cell(value=str(value), style=style)
        elif len(raw) == 3:
            value, rowspan, colspan = raw
            return Cell(value=str(value), rowspan=int(rowspan), colspan=int(colspan))
        elif len(raw) == 4:
            value, rowspan, colspan, style = raw
            if isinstance(style, CellStyle):
                return Cell(
                    value=str(value),
                    rowspan=int(rowspan),
                    colspan=int(colspan),
                    style=style,
                )
        raise ValueError(
            f"Invalid span tuple {raw!r}: expected (value, rowspan, colspan)"
            f" or (value, CellStyle) or (value, rowspan, colspan, CellStyle)"
        )

    return Cell(value=str(raw), rowspan=1, colspan=1)
