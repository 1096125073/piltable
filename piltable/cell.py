"""Cell data model for PilTable."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Cell:
    """Represents a single logical cell in the table grid.

    After layout resolution, each cell has a known render_rect
    (pixel coordinates of its bounding box).
    """

    value: str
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

    @property
    def render_rect(self) -> tuple[int, int, int, int]:
        return (self.render_x, self.render_y, self.render_w, self.render_h)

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
      - Plain value (str, int, float, etc.) -> Cell(value, 1, 1)
      - Tuple (value, rowspan, colspan) -> Cell with explicit spans
      - None -> placeholder Cell (occupied by a prior span)
    """
    if isinstance(raw, Cell):
        if not isinstance(raw.value, str):
            raw.value = str(raw.value)
        return raw
    if raw is None:
        return Cell(value="", rowspan=1, colspan=1, is_placeholder=True)

    if isinstance(raw, (list, tuple)):
        if len(raw) == 3:
            value, rowspan, colspan = raw
            return Cell(value=str(value), rowspan=int(rowspan), colspan=int(colspan))
        raise ValueError(
            f"Invalid span tuple {raw!r}: expected (value, rowspan, colspan)"
        )

    return Cell(value=str(raw), rowspan=1, colspan=1)
