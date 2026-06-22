"""06_three_line — 手动使用 Cell / Layout 绘制三线表 (学术论文风格).

三线表是学术论文中常用的表格格式，仅有三条横线：
  - 顶线（粗）：表格最上方
  - 表头线（细）：表头行与数据行之间
  - 底线（粗）：表格最下方
无竖线，无线条分隔数据行。

此示例展示 PilTable 的低级 API：手动构造 Cell 对象，
使用 compute_layout / render_table 进行渲染。"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from PIL import Image, ImageDraw
from piltable import Cell, CellStyle, FontManager, auto_detect_chinese_font
from piltable import TableStyle, compute_layout, render_table

font = auto_detect_chinese_font()
print(f"Using font: {font}")
fm = FontManager(font_path=font, size=13)

# 三线表：只有三条横线（顶线、表头线、底线），无竖线
header_style = CellStyle(bold=True, border_width=0, padding=6, text_align="center")
body_style = CellStyle(border_width=0, padding=6, text_align="center")

data = [
    [Cell("姓名", style=header_style), Cell("科目", style=header_style),
     Cell("成绩", style=header_style), Cell("等级", style=header_style)],
    [Cell("张三", style=body_style),   Cell("数学", style=body_style),
     Cell("95", style=body_style),     Cell("优秀", style=body_style)],
    [Cell("李四", style=body_style),   Cell("数学", style=body_style),
     Cell("88", style=body_style),     Cell("良好", style=body_style)],
    [Cell("王五", style=body_style),   Cell("数学", style=body_style),
     Cell("92", style=body_style),     Cell("优秀", style=body_style)],
]

layout = compute_layout(
    data, col_widths=[80, 80, 80, 80],
    font_manager=fm,
    style=TableStyle(cell=CellStyle(border_width=0)),
)
img = render_table(layout)

# 手动绘制三线表的 3 条横线
draw = ImageDraw.Draw(img)
W = layout.total_width
top = layout.row_offsets[1]       # 表头底部 = 第一行底部
bot = layout.row_offsets[-1] - 1  # 表格底部
draw.line([(0, 0), (W, 0)], fill="black", width=2)      # 顶线 (粗)
draw.line([(0, top), (W, top)], fill="black", width=1)  # 表头线 (细)
draw.line([(0, bot), (W, bot)], fill="black", width=2)  # 底线 (粗)

out = os.path.join(os.path.dirname(__file__), "output_three_line.png")
img.save(out)
print(f"Saved: {out}")
