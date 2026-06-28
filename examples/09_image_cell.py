"""09_image_cell — 在单元格中嵌入 PIL 图片，支持对齐和样式叠加."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from PIL import Image, ImageDraw
from piltable import PilTable, Cell, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
print(f"Using font: {font}")


def _make_chart(w: int, h: int, colors: list[str], label: str) -> Image.Image:
    """Create a simple colored block as a stand-in for a chart image."""
    img = Image.new("RGB", (w, h), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    # Draw colored bands
    band_h = h // len(colors)
    for i, color in enumerate(colors):
        draw.rectangle([0, i * band_h, w, (i + 1) * band_h], fill=color)
    # Draw label
    draw.text((w // 2 - 15, h // 2 - 6), label, fill="white")
    return img


# Generate some "chart" images
chart_small = _make_chart(100, 60, ["#E74C3C", "#3498DB", "#2ECC71"], "ABC")
chart_medium = _make_chart(160, 80, ["#9B59B6", "#F39C12", "#1ABC9C", "#E67E22"], "ABCD")
chart_wide = _make_chart(200, 50, ["#2980B9", "#E74C3C"], "AB")
chart_tall = _make_chart(80, 100, ["#1ABC9C", "#E74C3C", "#F39C12"], "ABC")

# Icons (small squares)
icon_user = _make_chart(30, 30, ["#3498DB"], "U")
icon_cart = _make_chart(30, 30, ["#E67E22"], "C")
icon_star = _make_chart(30, 30, ["#F1C40F"], "S")


# ── 表格 A：基础图片嵌入 ──────────────────────────
data_a = [
    ["Metric", "Chart", "Value"],
    ["Revenue", chart_small, "$45.2K"],
    ["Users", _make_chart(100, 60, ["#2980B9", "#8E44AD"], "UV"), "12.8K"],
    ["Satisfaction", _make_chart(100, 60, ["#2ECC71", "#E74C3C"], "OK"), "92%"],
]

img_a = (
    PilTable(data_a)
    .set_col_widths([140, 120, 100])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white", text_align="center"))
    .set_style(border_color="#BDC3C7", padding=8, text_align="center")
    .render()
)

out_a = os.path.join(os.path.dirname(__file__), "output_image_basic.png")
img_a.save(out_a)
print(f"Saved: {out_a}")


# ── 表格 B：图片对齐方式 ──────────────────────────
data_b = [
    ["Left", "Center", "Right"],
    [
        Cell(value="", image=chart_medium, style=CellStyle(bg_color="#F9F9F9")),
        Cell(value="", image=chart_medium, style=CellStyle(bg_color="#F9F9F9")),
        Cell(value="", image=chart_medium, style=CellStyle(bg_color="#F9F9F9")),
    ],
    ["Align left", "Align center", "Align right"],
]

img_b = (
    PilTable(data_b)
    .set_col_widths([180, 180, 180])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#8E44AD", text_color="white"))
    .set_style(border_color="#D2B4DE", padding=8, text_align="center")
    .set_cell_style(1, 0, text_align="left")
    .set_cell_style(1, 1, text_align="center")
    .set_cell_style(1, 2, text_align="right")
    .set_cell_style(2, 0, text_align="left")
    .set_cell_style(2, 2, text_align="right")
    .render()
)

out_b = os.path.join(os.path.dirname(__file__), "output_image_align.png")
img_b.save(out_b)
print(f"Saved: {out_b}")


# ── 表格 C：图标 + 文字混排，叠加单元格样式 ──────────
data_c = [
    ["Item", "Sales", "Icon"],
    [("Widget **Pro**", CellStyle(bold=True)), "$12,500", icon_star],
    ["Basic Widget", "$8,200", icon_cart],
    ["Premium **Kit**", "$15,300", icon_user],
]

img_c = (
    PilTable(data_c)
    .set_col_widths([160, 120, 60])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#E67E22", text_color="white", text_align="center"))
    .set_style(border_color="#D35400", padding=8, text_align="left")
    .set_cell_style(1, 1, bold=True, text_color="#E67E22")
    .set_cell_style(3, 1, bold=True, text_color="#E67E22")
    .render()
)

out_c = os.path.join(os.path.dirname(__file__), "output_image_mixed.png")
img_c.save(out_c)
print(f"Saved: {out_c}")
