"""Layout engine for PilTable — parses grid, resolves spans, wraps text, computes dimensions."""

from __future__ import annotations

from typing import Optional

from .cell import Cell, parse_cell_data
from .font import FontManager
from .style import CellStyle, TableStyle, merge_style


class Layout:
    """Holds the fully resolved table layout after layout computation."""

    def __init__(self) -> None:
        self.cells: list[list[Cell]] = []  # rows x cols after span expansion
        self.num_rows: int = 0
        self.num_cols: int = 0
        self.col_widths: list[int] = []  # pixel widths per column
        self.row_heights: list[int] = []  # pixel heights per row
        # Absolute pixel offsets (top-left of each row/col)
        self.row_offsets: list[int] = []
        self.col_offsets: list[int] = []
        self.total_width: int = 0
        self.total_height: int = 0
        self.font_manager: Optional[FontManager] = None
        self.table_style: Optional[TableStyle] = None


def _has_cjk(text: str) -> bool:
    """Check if text contains CJK characters (Chinese / Japanese / Korean)."""
    for ch in text:
        cp = ord(ch)
        if (
            (0x4E00 <= cp <= 0x9FFF)
            or (0x3400 <= cp <= 0x4DBF)
            or (0xF900 <= cp <= 0xFAFF)
            or (0x2E80 <= cp <= 0x2EFF)
            or (0x3000 <= cp <= 0x303F)
            or (0xFF00 <= cp <= 0xFFEF)
        ):
            return True
    return False


def wrap_text(
    text: str,
    max_width: int,
    font_manager: FontManager,
    bold: bool = False,
) -> list[str]:
    """Wrap text to fit within *max_width* pixels.

    For CJK text, breaks at every character.
    For Latin text, breaks at word boundaries.
    Returns a list of lines.
    """
    if max_width <= 0 or not text:
        return [text] if text else [""]

    # Split on explicit newlines first, then wrap each paragraph
    paragraphs = text.split("\n")
    all_lines: list[str] = []
    for para in paragraphs:
        if not para:
            all_lines.append("")
            continue
        if _has_cjk(para):
            lines = _wrap_cjk(para, max_width, font_manager, bold)
        else:
            lines = _wrap_latin(para, max_width, font_manager, bold)
        all_lines.extend(lines)
    return all_lines or [""]


def _wrap_cjk(
    text: str, max_width: int, font_manager: FontManager, bold: bool
) -> list[str]:
    """Wrap CJK text character by character."""
    lines: list[str] = []
    current_line = ""
    for ch in text:
        test_line = current_line + ch
        w, _ = font_manager.get_text_size(test_line, bold)
        if w > max_width and current_line:
            lines.append(current_line)
            current_line = ch
        else:
            current_line = test_line
    if current_line:
        lines.append(current_line)
    return lines or [""]


def _wrap_latin(
    text: str, max_width: int, font_manager: FontManager, bold: bool
) -> list[str]:
    """Wrap Latin text at word boundaries."""
    words = text.split(" ")
    lines: list[str] = []
    current_line = ""

    for word in words:
        test_line = (current_line + " " + word).strip()
        w, _ = font_manager.get_text_size(test_line, bold)
        if w > max_width and current_line:
            lines.append(current_line)
            current_line = word
        else:
            current_line = test_line

    if current_line:
        lines.append(current_line)
    return lines or [""]


def _line_count(text: str, max_width: int, font_manager: FontManager, bold: bool) -> int:
    """Return the number of lines text wraps into at *max_width*."""
    if text == "":
        return 1
    return len(wrap_text(text, max_width, font_manager, bold))


def compute_layout(
    data: list[list],
    col_widths: Optional[list[int]] = None,
    font_manager: Optional[FontManager] = None,
    style: Optional[TableStyle] = None,
) -> Layout:
    """Main layout routine: parse input, resolve spans, calculate dimensions.

    Returns a fully populated Layout object.
    """
    if font_manager is None:
        font_manager = FontManager()
    if style is None:
        style = TableStyle()

    # Step 1: Parse raw data into Cell grid
    raw_rows = len(data)
    raw_cols = max(len(row) for row in data) if data else 0

    # Parse cells
    cells: list[list[Cell]] = []
    for r, row in enumerate(data):
        parsed_row: list[Cell] = []
        for c, raw in enumerate(row):
            cell = parse_cell_data(raw)
            cell.grid_row = r
            cell.grid_col = c
            parsed_row.append(cell)
        # Pad with empty cells to match max columns
        while len(parsed_row) < raw_cols:
            pad = Cell(value="", grid_row=r, grid_col=len(parsed_row))
            parsed_row.append(pad)
        cells.append(parsed_row)

    # Step 2: Expand spans into a virtual grid
    expanded: list[list[Optional[Cell]]] = [
        [None] * raw_cols for _ in range(raw_rows)
    ]

    for r in range(raw_rows):
        for c in range(raw_cols):
            if expanded[r][c] is not None:
                continue  # already occupied by a prior span

            cell = cells[r][c]
            if cell.is_placeholder:
                # Not covered by any prior span → standalone empty cell
                cell.is_placeholder = False
                expanded[r][c] = cell
                continue

            # Place the main cell and mark spanned cells
            rs = min(cell.rowspan, raw_rows - r)
            cs = min(cell.colspan, raw_cols - c)

            for dr in range(rs):
                for dc in range(cs):
                    if expanded[r + dr][c + dc] is None:
                        placeholder = Cell(
                            value="",
                            rowspan=1,
                            colspan=1,
                            is_placeholder=True,
                            grid_row=r + dr,
                            grid_col=c + dc,
                        )
                        expanded[r + dr][c + dc] = placeholder

            # Put the actual cell at its origin
            expanded[r][c] = cell
            # Update the cell's own rowspan/colspan to what was actually allocated
            cell.rowspan = rs
            cell.colspan = cs

    # Step 3: Build the resolved grid (remove None gaps)
    num_rows = len(expanded)
    num_cols = raw_cols

    # For each cell, assign its definitive grid position
    resolved_cells: list[list[Cell]] = []
    for r in range(num_rows):
        row_cells: list[Cell] = []
        for c in range(num_cols):
            cell = expanded[r][c]
            if cell is None:
                # This can happen if the user's grid has gaps — fill with empty
                cell = Cell(value="", is_placeholder=True, grid_row=r, grid_col=c)
            row_cells.append(cell)
        resolved_cells.append(row_cells)

    # Step 4: Compute column widths
    if col_widths and len(col_widths) == num_cols:
        final_col_widths = list(col_widths)
    else:
        # Auto-fit from content
        final_col_widths = _auto_col_widths(
            resolved_cells, num_rows, num_cols, font_manager, style
        )

    # Step 5: Compute row heights (accounting for text wrapping)
    final_row_heights = _compute_row_heights(
        resolved_cells, num_rows, num_cols, final_col_widths, font_manager, style
    )

    # Step 6: Compute pixel offsets
    row_offsets = [0]
    for h in final_row_heights:
        row_offsets.append(row_offsets[-1] + h)

    col_offsets = [0]
    for w in final_col_widths:
        col_offsets.append(col_offsets[-1] + w)

    total_width = col_offsets[-1]
    total_height = row_offsets[-1]

    # Step 7: Assign render positions to each cell
    for r in range(num_rows):
        for c in range(num_cols):
            cell = resolved_cells[r][c]
            if cell.is_placeholder and not _is_origin_cell(cell, r, c, resolved_cells):
                continue
            # For spanned cells, the render area covers from origin to end of span
            end_row = min(r + cell.rowspan, num_rows) - 1
            end_col = min(c + cell.colspan, num_cols) - 1
            cell.render_x = col_offsets[c]
            cell.render_y = row_offsets[r]
            cell.render_w = col_offsets[end_col + 1] - col_offsets[c]
            cell.render_h = row_offsets[end_row + 1] - row_offsets[r]

    # Build layout object
    layout = Layout()
    layout.cells = resolved_cells
    layout.num_rows = num_rows
    layout.num_cols = num_cols
    layout.col_widths = final_col_widths
    layout.row_heights = final_row_heights
    layout.row_offsets = row_offsets
    layout.col_offsets = col_offsets
    layout.total_width = total_width
    layout.total_height = total_height
    layout.font_manager = font_manager
    layout.table_style = style

    return layout


def _is_origin_cell(cell: Cell, r: int, c: int, grid: list[list[Cell]]) -> bool:
    """Check if this is the origin cell of a span (the one that holds the value)."""
    if cell.is_placeholder:
        return False
    # Check if any non-placeholder cell above or to the left spans to this position
    for dr in range(1, cell.rowspan + 1):
        for dc in range(1, cell.colspan + 1):
            pr, pc = r - dr, c - dc
            if pr >= 0 and pc >= 0:
                other = grid[pr][pc]
                if (
                    not other.is_placeholder
                    and pr + other.rowspan > r
                    and pc + other.colspan > c
                ):
                    return False
    return True


def _auto_col_widths(
    cells: list[list[Cell]],
    num_rows: int,
    num_cols: int,
    font_manager: FontManager,
    style: TableStyle,
) -> list[int]:
    """Auto-fit column widths based on the widest content in each column."""
    widths = [0] * num_cols
    padding = style.cell.padding

    for r in range(num_rows):
        for c in range(num_cols):
            cell = cells[r][c]
            if cell.is_placeholder:
                content_width = 0
            else:
                cell_style = merge_style(style.cell, cell.style, r < style.header_rows, style.header)
                fs = cell_style.font_size or font_manager.size
                # Font for text measurement
                meas_font = FontManager(
                    font_path=font_manager.font_path,
                    size=fs,
                )
                w, _ = meas_font.get_text_size(cell.value, cell_style.bold)

            # For spanned cells, divide width across columns
            if cell.colspan > 1 and not cell.is_placeholder:
                w_per_col = (w + padding * 2) // cell.colspan
                for dc in range(cell.colspan):
                    if c + dc < num_cols:
                        widths[c + dc] = max(widths[c + dc], w_per_col)
            elif not cell.is_placeholder:
                widths[c] = max(widths[c], w + padding * 2)

    # Apply minimum column width
    min_col_w = font_manager.get_text_size("AA", False)[0] + padding * 2
    widths = [max(w, min_col_w) for w in widths]

    return widths


def _compute_row_heights(
    cells: list[list[Cell]],
    num_rows: int,
    num_cols: int,
    col_widths: list[int],
    font_manager: FontManager,
    style: TableStyle,
) -> list[int]:
    """Compute row heights, accounting for text wrapping in each cell."""
    heights = [0] * num_rows
    padding = style.cell.padding

    for r in range(num_rows):
        for c in range(num_cols):
            cell = cells[r][c]
            if cell.is_placeholder:
                continue

            cell_style = merge_style(style.cell, cell.style, r < style.header_rows, style.header)
            fs = cell_style.font_size or font_manager.size
            meas_font = FontManager(
                font_path=font_manager.font_path,
                size=fs,
            )
            line_h = meas_font.get_line_height(cell_style.bold)

            # Available width for this cell = total spanned width - padding
            spanned_w = sum(col_widths[c : c + cell.colspan])
            avail_w = max(1, spanned_w - padding * 2)

            lines = wrap_text(cell.value, avail_w, meas_font, cell_style.bold)
            num_lines = max(len(lines), 1)
            cell_h = num_lines * line_h + padding * 2

            # Distribute height across spanned rows
            if cell.rowspan > 1:
                h_per_row = cell_h // cell.rowspan
                for dr in range(cell.rowspan):
                    if r + dr < num_rows:
                        heights[r + dr] = max(heights[r + dr], h_per_row)
            else:
                heights[r] = max(heights[r], cell_h)

    # Apply minimum row height
    min_row_h = font_manager.get_line_height() + padding * 2
    heights = [max(h, min_row_h) for h in heights]

    return heights
