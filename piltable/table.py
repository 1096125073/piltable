"""PilTable — main entry point for the table drawing library."""

from __future__ import annotations

from typing import Optional, Union

from PIL import Image

from .cell import Cell, parse_cell_data
from .font import ChineseFont, FontManager, FontPreset, detect_font
from .layout import Layout, compute_layout
from .renderer import render_table
from .style import CellStyle, ColorType, TableStyle


class PilTable:
    """A PIL-based table drawing utility.

    Accepts a 2D list of data where:
      - Plain values (str, int, float) are single cells.
      - ``None`` marks a cell occupied by a prior span.
      - ``(value, rowspan, colspan)`` tuples create merged cells.

    Basic usage::

        data = [
            ["Name", "Age", "City"],
            ["Alice", 30, "Beijing"],
            ["Bob", 25, "Shanghai"],
        ]
        table = PilTable(data)
        table.set_col_widths([100, 60, 120])
        img = table.render()
        img.save("table.png")

    Or the shorthand::

        PilTable(data).save("table.png")
    """

    def __init__(
        self,
        data: list[list],
        style: Optional[TableStyle] = None,
        col_widths: Optional[list[int]] = None,
    ):
        if not data or not data[0]:
            raise ValueError("Table data must be a non-empty 2D list.")
        if any(not row for row in data):
            raise ValueError("All rows in table data must be non-empty.")

        self._data = [[parse_cell_data(item) for item in row] for row in data]
        self._style = style or TableStyle()
        self._col_widths = col_widths
        self._font_manager = FontManager()
        self._rendered: Optional[Image.Image] = None

    # ── Configuration methods (chainable) ──────────────────────────────

    def set_col_widths(self, widths: list[int]) -> "PilTable":
        """Set column widths in pixels. Must match the number of columns."""
        if widths and self._data:
            expected = max(len(row) for row in self._data)
            if len(widths) != expected:
                raise ValueError(
                    f"Expected {expected} column widths, got {len(widths)}"
                )
        self._col_widths = list(widths)
        self._rendered = None
        return self

    def set_font(
        self,
        path: Optional[str] = None,
        size: int = 14,
        bold_path: Optional[str] = None,
        prefer: Optional[ChineseFont] = None,
    ) -> "PilTable":
        """Configure the font used for table text.

        Args:
            path: Path to a TrueType font file. If ``None``, use font from
                  the ``piltable/fonts/`` directory.
            size: Font size in points (default 14).
            bold_path: Optional path to the bold variant. When ``None``, bold
                      is simulated via ``stroke_width``.
            prefer: A :class:`ChineseFont` enum member to look up in
                    ``piltable/fonts/``.  Ignored when *path* is provided.
                    Raises ``FileNotFoundError`` if the file is missing.
        """
        if prefer is not None:
            path, bold_path = detect_font(prefer=prefer)
        self._font_manager.font_path = path or self._font_manager.font_path
        self._font_manager.size = size
        if bold_path is not None:
            self._font_manager.bold_font_path = bold_path
        self._rendered = None
        return self

    def set_style(self, **kwargs) -> "PilTable":
        """Override default cell style properties.

        Accepts the same keyword arguments as :class:`CellStyle`.
        Examples::

            table.set_style(border_color="gray", padding=8, text_align="center")
        """
        cell_attrs = {k for k in dir(self._style.cell) if not k.startswith("_")}
        table_attrs = {k for k in dir(self._style) if not k.startswith("_")}
        unknown = [k for k in kwargs if k not in cell_attrs and k not in table_attrs]
        if unknown:
            raise ValueError(f"Unknown style attribute(s): {', '.join(unknown)}")
        for key in kwargs:
            if hasattr(self._style.cell, key):
                setattr(self._style.cell, key, kwargs[key])
            else:
                # Check if it's a TableStyle-level attribute
                if hasattr(self._style, key):
                    setattr(self._style, key, kwargs[key])
        self._rendered = None
        return self

    def set_header_row(
        self,
        rows: int = 1,
        style: Optional[CellStyle] = None,
    ) -> "PilTable":
        """Mark the first *rows* rows as header with optional distinct style.

        Args:
            rows: Number of header rows (default 1).
            style: :class:`CellStyle` overrides for header cells.
        """
        self._style.header_rows = rows
        if style is not None:
            self._style.header = style
        self._rendered = None
        return self

    def set_cell_style(
        self, row: int, col: int, **kwargs
    ) -> "PilTable":
        """Set style for the cell at ``(row, col)``.

        Accepts the same keyword arguments as :class:`CellStyle`.
        Chainable — returns ``self``.

        Examples::

            table.set_cell_style(0, 0, bg_color="yellow", text_color="red")
            table.set_cell_style(2, 1, font_size=18, bold=True)
        """
        if row < 0 or col < 0:
            raise ValueError(f"Cell indices must be non-negative, got ({row}, {col})")
        try:
            cell = self._data[row][col]
        except IndexError:
            max_row = len(self._data)
            max_col = max(len(r) for r in self._data) if self._data else 0
            raise IndexError(
                f"Cell ({row}, {col}) is out of bounds for a "
                f"{max_row}x{max_col} table"
            ) from None
        if cell.style is None:
            cell.style = CellStyle(**kwargs)
        else:
            for k, v in kwargs.items():
                if hasattr(cell.style, k):
                    setattr(cell.style, k, v)
        self._rendered = None
        return self

    # ── Rendering ──────────────────────────────────────────────────────

    def _compute(self) -> Layout:
        """Compute the full table layout."""
        return compute_layout(
            data=self._data,
            col_widths=self._col_widths,
            font_manager=self._font_manager,
            style=self._style,
        )

    def render(self) -> Image.Image:
        """Render the table and return a PIL Image."""
        if self._rendered is not None:
            return self._rendered

        layout = self._compute()
        self._rendered = render_table(layout)
        return self._rendered

    def save(self, path: str, **kwargs) -> None:
        """Render the table and save to *path*.

        Extra keyword arguments are forwarded to :meth:`Image.save`.
        """
        img = self.render()
        img.save(path, **kwargs)
