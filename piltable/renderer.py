"""Rendering engine for PilTable — draws cells, borders, backgrounds, and text."""

from __future__ import annotations

from PIL import Image, ImageDraw

from .font import FontManager
from .layout import Layout, wrap_text
from .style import CellStyle, TableStyle, _parse_color, merge_style


def render_table(layout: Layout) -> Image.Image:
    """Render a fully computed Layout into a PIL Image."""

    fm = layout.font_manager
    style = layout.table_style or TableStyle()

    # Table background
    if style.table_bg_color is not None:
        bg_rgb = _parse_color(style.table_bg_color)
    else:
        bg_rgb = (255, 255, 255)

    # Create canvas
    img = Image.new(
        "RGB",
        (layout.total_width, layout.total_height),
        bg_rgb,
    )
    draw = ImageDraw.Draw(img)

    # Draw each cell (skip placeholders — they are covered by their origin cell)
    for r in range(layout.num_rows):
        for c in range(layout.num_cols):
            cell = layout.cells[r][c]
            if cell.is_placeholder:
                continue

            cell_style = merge_style(
                style.cell, cell.style, r < style.header_rows, style.header
            )

            _render_cell(draw, cell.render_x, cell.render_y, cell.render_w, cell.render_h, cell.value, cell_style, fm)

    # Draw outer border (cells' right/bottom edges fall outside the image)
    outer_bw = style.cell.border_width
    if outer_bw > 0:
        outer_bc = _parse_color(style.cell.border_color)
        draw.rectangle(
            [0, 0, layout.total_width - 1, layout.total_height - 1],
            outline=outer_bc,
            width=outer_bw,
        )

    return img


def _render_cell(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    text: str,
    cell_style: CellStyle,
    fm: FontManager,
) -> None:
    """Render a single cell: background, border, and text."""

    # --- Background ---
    if cell_style.bg_color is not None:
        bg = _parse_color(cell_style.bg_color)
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg)

    # --- Border ---
    bw = cell_style.border_width
    bc = _parse_color(cell_style.border_color)
    if bw > 0:
        # Draw four edges
        coords = [
            (x, y, x + w, y),  # top
            (x, y + h, x + w, y + h),  # bottom
            (x, y, x, y + h),  # left
            (x + w, y, x + w, y + h),  # right
        ]
        for x1, y1, x2, y2 in coords:
            draw.line([x1, y1, x2, y2], fill=bc, width=bw)

    # --- Text ---
    pad = cell_style.padding
    inner_x = x + pad
    inner_y = y + pad
    inner_w = max(1, w - pad * 2)
    inner_h = max(1, h - pad * 2)

    # Get per-cell font
    fs = cell_style.font_size or fm.size
    cell_fm = FontManager(
        font_path=fm.font_path,
        size=fs,
    )
    font = cell_fm.get_font(cell_style.bold)
    color = _parse_color(cell_style.text_color)

    # Wrap text
    lines = wrap_text(text, inner_w, cell_fm, cell_style.bold)
    line_h = cell_fm.get_line_height(cell_style.bold)
    total_text_h = len(lines) * line_h

    # Vertical centering
    text_y = inner_y + (inner_h - total_text_h) // 2

    # Draw each line
    for line in lines:
        line_w, _ = cell_fm.get_text_size(line, cell_style.bold)

        # Horizontal alignment
        if cell_style.text_align == "left":
            text_x = inner_x
        elif cell_style.text_align == "right":
            text_x = inner_x + inner_w - line_w
        else:  # center
            text_x = inner_x + (inner_w - line_w) // 2

        draw.text((text_x, text_y), line, font=font, fill=color)
        text_y += line_h
