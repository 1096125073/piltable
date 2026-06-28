"""Rendering engine for PilTable — draws cells, borders, backgrounds, and text."""

from __future__ import annotations

import re

from PIL import Image, ImageDraw

from .font import FontManager
from .layout import Layout, wrap_text
from .style import CellStyle, TableStyle, _parse_color, merge_style

_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")


def _parse_bold_segments(text: str) -> list[tuple[str, bool]]:
    """Split text into (segment, is_bold) tuples based on ``**…**`` markers."""
    parts = _BOLD_RE.split(text)
    return [(parts[i], i % 2 == 1) for i in range(len(parts)) if parts[i]]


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

            _render_cell(draw, img, cell.render_x, cell.render_y, cell.render_w, cell.render_h, cell.value, cell_style, fm, image=cell.image)

    # Draw outer border on right and bottom edges only.
    # Cell borders already cover the top and left edges; the right/bottom cell borders
    # fall at x=total_width / y=total_height which is outside the image, so we draw
    # them explicitly here to keep all four sides consistent.
    outer_bw = style.cell.border_width
    if outer_bw > 0:
        outer_bc = _parse_color(style.cell.border_color)
        tw, th = layout.total_width, layout.total_height
        draw.line([tw - 1, 0, tw - 1, th - 1], fill=outer_bc, width=outer_bw)  # right
        draw.line([0, th - 1, tw - 1, th - 1], fill=outer_bc, width=outer_bw)  # bottom

    return img


def _render_cell(
    draw: ImageDraw.ImageDraw,
    canvas: Image.Image,
    x: int,
    y: int,
    w: int,
    h: int,
    text: str,
    cell_style: CellStyle,
    fm: FontManager,
    image: Image.Image | None = None,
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

    # --- Content area (shared by image and text) ---
    pad = cell_style.padding
    inner_x = x + pad
    inner_y = y + pad
    inner_w = max(1, w - pad * 2)
    inner_h = max(1, h - pad * 2)

    # --- Image (takes priority over text) ---
    if image is not None:
        img_w, img_h = image.size
        # Horizontal alignment (reuse text_align)
        if cell_style.text_align == "left":
            px = inner_x
        elif cell_style.text_align == "right":
            px = inner_x + inner_w - img_w
        else:  # center
            px = inner_x + (inner_w - img_w) // 2
        # Vertical centering
        py = inner_y + (inner_h - img_h) // 2
        # Paste with alpha mask if RGBA
        canvas.paste(image, (px, py), image if image.mode == "RGBA" else None)
        return

    # --- Text ---
    fs = cell_style.font_size or fm.size
    cell_fm = FontManager(
        font_path=fm.font_path,
        size=fs,
    )
    color = _parse_color(cell_style.text_color)

    # Detect inline **bold** markers; when present, use conservative
    # (bold) wrapping so bold segments never overflow.
    has_rich_bold = not cell_style.bold and "**" in text
    wrap_bold = cell_style.bold or has_rich_bold

    lines = wrap_text(text, inner_w, cell_fm, wrap_bold)
    line_h = cell_fm.get_line_height(wrap_bold)
    num_lines = len(lines)
    total_text_h = num_lines * line_h + (num_lines - 1) * cell_style.line_spacing

    # Vertical centering
    text_y = inner_y + (inner_h - total_text_h) // 2

    # Draw each line
    for line in lines:
        if cell_style.bold or "**" not in line:
            # Simple single-font line (fast path)
            line_w, _ = cell_fm.get_text_size(line, cell_style.bold)
            if cell_style.text_align == "left":
                tx = inner_x
            elif cell_style.text_align == "right":
                tx = inner_x + inner_w - line_w
            else:  # center
                tx = inner_x + (inner_w - line_w) // 2
            draw.text((tx, text_y), line, font=cell_fm.get_font(cell_style.bold), fill=color)
        else:
            # Rich line: render **bold** segments individually
            segments = _parse_bold_segments(line)
            total_w = sum(cell_fm.get_text_size(s, b)[0] for s, b in segments)
            if cell_style.text_align == "left":
                tx = inner_x
            elif cell_style.text_align == "right":
                tx = inner_x + inner_w - total_w
            else:  # center
                tx = inner_x + (inner_w - total_w) // 2
            for seg_text, seg_bold in segments:
                seg_font = cell_fm.get_font(seg_bold)
                draw.text((tx, text_y), seg_text, font=seg_font, fill=color)
                sw, _ = cell_fm.get_text_size(seg_text, seg_bold)
                tx += sw

        text_y += line_h + cell_style.line_spacing
