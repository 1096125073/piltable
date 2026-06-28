"""Style definitions for PilTable."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Union

ColorType = Union[str, tuple[int, int, int], tuple[int, int, int, int]]


def _parse_color(color: ColorType) -> tuple[int, int, int]:
    """Parse a color into an (R, G, B) tuple.

    Supports:
    - Named colours (PIL colour names e.g. 'black', 'red', 'white')
    - Hex strings  '#RRGGBB'
    - (R, G, B)    tuples
    - (R, G, B, A) tuples  (alpha stripped)
    """
    if isinstance(color, str):
        try:
            from PIL import ImageColor

            return ImageColor.getrgb(color.strip())[:3]  # type: ignore[return-value]
        except Exception:
            return (0, 0, 0)
    if isinstance(color, (list, tuple)):
        return (int(color[0]), int(color[1]), int(color[2]))
    return (0, 0, 0)


@dataclass
class CellStyle:
    """Per-cell or default style."""

    font_size: Optional[int] = None
    bold: bool = False
    text_color: ColorType = "black"
    bg_color: Optional[ColorType] = None
    text_align: str = "center"  # left | center | right
    padding: int = 6
    line_spacing: int = 0  # extra pixels between lines of multi-line text
    border_width: int = 1
    border_color: ColorType = "black"

    def __post_init__(self) -> None:
        # Normalise text_align
        align = self.text_align.strip().lower()
        if align not in ("left", "center", "right"):
            raise ValueError(f"Invalid text_align: {self.text_align!r}")
        object.__setattr__(self, "text_align", align)


@dataclass
class TableStyle:
    """Top-level table style.

    Attributes:
        cell:       Default style inherited by every cell.
        header_rows: Number of initial rows treated as header.
        header:     Optional overrides for header cells (merged with cell defaults).
    """

    cell: CellStyle = field(default_factory=lambda: CellStyle())
    header_rows: int = 0
    header: Optional[CellStyle] = None

    # Table-level spacing
    table_padding: int = 0  # extra whitespace around the whole table

    # Background for the entire table image (before any cells)
    table_bg_color: Optional[ColorType] = None


def merge_style(
    base: CellStyle,
    override: Optional[CellStyle],
    is_header: bool = False,
    header_style: Optional[CellStyle] = None,
) -> CellStyle:
    """Merge an override onto a base style, optionally applying header overrides."""

    def _merge(b: CellStyle, o: Optional[CellStyle]) -> CellStyle:
        if o is None:
            return b
        kwargs = {}
        for attr in (
            "font_size",
            "bold",
            "text_color",
            "bg_color",
            "text_align",
            "padding",
            "line_spacing",
            "border_width",
            "border_color",
        ):
            v = getattr(o, attr)
            if v is not None and v != getattr(CellStyle(), attr):
                kwargs[attr] = v
        return CellStyle(**{**{a: getattr(b, a) for a in CellStyle.__dataclass_fields__}, **kwargs})

    style = _merge(base, override)
    if is_header and header_style is not None:
        style = _merge(style, header_style)
    return style
