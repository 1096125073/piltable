# PilTable

**PilTable** 是一个基于 Pillow 的 Python 表格绘制库——**只需 `pip install pillow` 一个依赖**，即可从二维数据生成美观的表格图片。

| 方案 | 依赖 |
|------|------|
| HTML + CSS 渲染 | `weasyprint` / `selenium` — 整个浏览器引擎 |
| matplotlib | 上百 MB 科学计算栈 |
| reportlab | 庞大专业排版库 |
| **PilTable** | **仅 Pillow** |

无需浏览器、无需排版引擎、无需系统级工具。同时还支持：
- **中文显示** — 放入字体文件即可
- **行内粗体** — `**xxx**` 语法，一个单元格内混合加粗
- **PIL 图片嵌入** — 单元格直接放图表、图标

---

## 安装

```bash
pip install pillow
```

或将 `piltable/` 目录放入项目即可使用。

---

## 3 分钟上手

```python
from piltable import PilTable, CellStyle

data = [
    ["Name", "Age", "City", "Score"],
    ["Alice", 30, "New York", 95],
    ["Bob", 25, "Los Angeles", 88],
    ["Charlie", 35, "Chicago", 92],
]

PilTable(data) \
    .set_col_widths([120, 60, 140, 80]) \
    .set_font(size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#D0D0D0")) \
    .save("table.png")
```

![基础表格](examples/output_basic.png)

> `.set_font()` 不传路径时，自动加载 `piltable/fonts/` 目录下的字体。

---

## 功能速览

| 样式色彩 | 单元格合并 | 逐格控制 | 富文本加粗 | 中文支持 | 嵌入图片 |
|:---:|:---:|:---:|:---:|:---:|:---:|
| ![样式](examples/output_styling_left.png) | ![合并](examples/output_merge_mixed.png) | ![逐格](examples/output_cell_style_zebra.png) | ![粗体](examples/output_rich_basic.png) | ![中文](examples/output_chinese.png) | ![图片](examples/output_image_basic.png) |

---

## 渐进教程

从简单的表格样式，到单元格合并、富文本、图片嵌入——逐步解锁 PilTable 的全部能力。

---

### 1️⃣ 样式与色彩

通过 `set_style(**kwargs)` 一键设置默认样式，`set_header_row()` 指定表头独立样式：

```python
PilTable(data) \
    .set_col_widths([100, 160, 100, 120]) \
    .set_font(size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white")) \
    .set_style(border_color="#BDC3C7", border_width=1, padding=8, text_align="center") \
    .save("styled.png")
```

也可以设为无边框 + 左对齐：

```python
.set_style(border_width=0, padding=10, text_align="left")
```

| 深色表头 | 无边框左对齐 | 绿色主题 |
|:---:|:---:|:---:|
| ![深色](examples/output_styling_dark.png) | ![左对齐](examples/output_styling_left.png) | ![绿色](examples/output_styling_green.png) |

---

### 2️⃣ 单元格合并

用 `(value, rowspan, colspan)` 元组合并单元格，被占用的位置填 `None`：

```python
data = [
    [("Project Report", 1, 4)],                    # 标题横跨 4 列
    ["Project", "Member", "Role", "Hours"],
    [("Alpha", 3, 1), "Alice", "PM", 120],         # Alpha 纵向跨 3 行
    [None, "Bob", "Dev", 160],
    [None, "Charlie", "QA", 80],
]
```

复杂的合并也毫无压力——典型的中文成绩表：

```python
data = [
    [("成绩单", 1, 5)],
    ["姓名", ("第一学期", 1, 2), None, ("第二学期", 1, 2), None],
    [None, "语文", "数学", "语文", "数学"],
    [("张三", 2, 1), 92, 88, 85, 90],
    [None, 78, 95, 82, 87],
    ["李四", 88, 76, 91, 84],
]
```

| 行合并 | 列合并 | 混合合并 | 成绩单 |
|:---:|:---:|:---:|:---:|
| ![行合并](examples/output_merge_rowspan.png) | ![列合并](examples/output_merge_colspan.png) | ![混合合并](examples/output_merge_mixed.png) | ![成绩单](examples/output_chinese.png) |

---

### 3️⃣ 逐格控制

两种方式精确控制任意单元格：

**方式一：`set_cell_style(row, col, **kwargs)`** — 链式调用，表格数据定好后单独设置：

```python
table = PilTable(data)
table.set_cell_style(0, 0, bg_color="yellow", bold=True)
table.set_cell_style(2, 1, text_color="red", font_size=16)
```

**方式二：行内声明** — 在数据中直接带样式：

```python
data = [
    [("Name", CellStyle(bold=True, bg_color="#3498DB", text_color="white")), "Age"],
    [("Alice", CellStyle(bg_color="#EBF5FB")), 30],
]
```

合并 + 样式组合：`(value, rowspan, colspan, CellStyle)`：

```python
data = [[("Title", 1, 2, CellStyle(bg_color="#F0F0F0")), None], ["A", "B"]]
```

| 斑马纹 | 行内样式 | 合并+样式 |
|:---:|:---:|:---:|
| ![斑马纹](examples/output_cell_style_zebra.png) | ![行内](examples/output_cell_style_inline.png) | ![合并样式](examples/output_cell_style_merge.png) |

---

### 4️⃣ 加粗与富文本

在文本中用 `**xxx**` 包裹部分文字，渲染为粗体其余正常——无需额外配置：

```python
data = [
    ["Item", "Description"],
    ["Laptop", "**15-inch**, 16GB RAM, 512GB SSD"],
    ["Mouse", "Wireless, **ergonomic** design"],
    ["Keyboard", "Mechanical **RGB** backlit"],
]

PilTable(data) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white")) \
    .set_style(padding=8, text_align="left") \
    .save("rich.png")
```

中文同样支持，可以混合使用：

```python
"请在下周五前提交 **注意** 检查 → 中英文 **mixed** 使用"
```

| 基础粗体 | 叠加样式 | 中文粗体 |
|:---:|:---:|:---:|
| ![基础](examples/output_rich_basic.png) | ![样式](examples/output_rich_styled.png) | ![中文](examples/output_rich_chinese.png) |

---

### 5️⃣ 中文字体

PilTable 不自带字体文件。在 `piltable/fonts/` 目录放入 `.ttf` / `.ttc` / `.otf` 字体文件后，调用 `set_font()` 即可自动加载：

```
piltable/
├── fonts/
│   ├── NotoSerifCJK-Regular.ttc    # ← Regular 字体
│   └── NotoSerifCJK-Bold.ttc       # ← Bold 变体（可选，放一起自动识别）
└── font.py
```

```python
PilTable(data).set_font(size=14)      # 自动使用 fonts/ 目录下的字体
```

如果目录下有多个字体，可以用 `prefer` 按文件名指定：

```python
PilTable(data).set_font(prefer=FontPreset.NOTO_SERIF_CJK.value, size=14)
```

或直接传绝对路径：

```python
PilTable(data).set_font(path="/usr/share/fonts/.../font.ttf", size=14)
```

#### ChineseFont 常量

| 常量 | 文件名 | 说明 |
|------|--------|------|
| `NOTO_SERIF_CJK` | `NotoSerifCJK-Regular.ttc` | Noto Serif CJK SC — 宋体风格 |

#### Linux 快速开始

```bash
# 安装 Noto CJK 字体
sudo apt install fonts-noto-cjk

# 复制宋体风格字体到项目
cp /usr/share/fonts/truetype/noto/NotoSerifCJK-Regular.ttc \
   /usr/share/fonts/truetype/noto/NotoSerifCJK-Bold.ttc \
   path/to/your/piltable/fonts/
```

> **找不到字体？** 如果 `fonts/` 目录为空，回退到 PIL 默认字体（仅能渲染 ASCII 字符）。不会有任何报错。放入字体文件后无需修改代码即可使用。

---

### 6️⃣ 文字自动换行

当列宽不足时自动换行。英文按词拆行，中文按字拆行：

```python
data = [
    ["Short", "Medium length text", "Very long text that will wrap " * 4],
    ["A", "B", "C"],
]

PilTable(data) \
    .set_col_widths([60, 140, 200]) \
    .set_style(padding=6, text_align="left") \
    .save("wrapping.png")
```

| 英文自动换行 | 中文自动换行 |
|:---:|:---:|
| ![英文](examples/output_wrapping_english.png) | ![中文](examples/output_wrapping_chinese.png) |

布局引擎自动计算行高，无需手动指定。

也可以通过 `line_spacing` 控制多行文字之间的行间距：

```python
table.set_cell_style(1, 0, line_spacing=8)   # 宽松行距
table.set_style(line_spacing=4)                # 全局行距
```

对比效果：

![行间距](examples/output_line_spacing.png)

---

### 7️⃣ 嵌入图片

在单元格中直接放置 PIL Image 对象，支持对齐方式：

```python
from PIL import Image

chart = Image.open("chart.png")
data = [
    ["Metric", "Chart"],
    ["Revenue", chart],                # ← PIL Image 自动识别为图片单元格
    ["Users", icon_image],
]

PilTable(data) \
    .set_col_widths([100, 200]) \
    .set_cell_style(1, 1, text_align="center") \
    .save("image_table.png")
```

图片支持三种对齐：`left` / `center` / `right`，通过 `set_cell_style(row, col, text_align="left")` 控制。

也可用 `Cell` 对象构造，同时设置图片 + 文字 + 样式：

```python
Cell(value="描述文字", image=chart_img, style=CellStyle(bg_color="#F9F9F9"))
```

| 基础嵌入 | 对齐控制 | 图标+文字混排 |
|:---:|:---:|:---:|
| ![图片嵌入](examples/output_image_basic.png) | ![图片对齐](examples/output_image_align.png) | ![混排](examples/output_image_mixed.png) |

---

### 8️⃣ 三线表（底层 API）

学术论文风格——仅顶线、表头线、底线三条横线。通过 `compute_layout()` + `render_table()` 底层接口手动控制渲染：

```python
from PIL import ImageDraw
from piltable import Cell, CellStyle, TableStyle, FontManager, compute_layout, render_table

layout = compute_layout(
    data, col_widths=[80] * 4,
    font_manager=fm,
    style=TableStyle(cell=CellStyle(border_width=0)),
)
img = render_table(layout)

# 手动绘制三条横线
draw = ImageDraw.Draw(img)
W = layout.total_width
top = layout.row_offsets[1]       # 表头底部
bot = layout.row_offsets[-1] - 1  # 表格底部
draw.line([(0, 0), (W, 0)], fill="black", width=2)       # 顶线（粗）
draw.line([(0, top), (W, top)], fill="black", width=1)   # 表头线（细）
draw.line([(0, bot), (W, bot)], fill="black", width=2)   # 底线（粗）
```

![三线表](examples/output_three_line.png)

> 底层 API 适用于需要完全控制渲染流程的场景，如自定义表格边框样式、叠加图形元素等。

---

## 数据格式

`PilTable` 接受二维列表，支持以下单元格格式：

| 格式 | 示例 | 说明 |
|------|------|------|
| 纯值 | `"Alice"`, `30`, `3.14` | 自动转字符串 |
| 合并 | `("标题", 1, 3)` | `(value, rowspan, colspan)` |
| 样式 | `("Alice", CellStyle(...))` | `(value, CellStyle)` 行内样式 |
| 合并+样式 | `("标题", 1, 3, CellStyle(...))` | `(value, rowspan, colspan, CellStyle)` |
| 图片 | `PIL.Image.Image` 对象 | 自动创建图片单元格 |
| 显式构造 | `Cell(value="", image=img, style=…)` | 低层级精细控制 |
| None | `None` | 被合并占用的空位 |

---

## API 参考

### `PilTable(data, style=None, col_widths=None)`

| 方法 | 说明 |
|------|------|
| `.set_col_widths(widths)` | 设置列宽（像素），数量需匹配列数 |
| `.set_font(path, size, bold_path, prefer)` | 设置字体。`path=None` 使用 `fonts/` 目录字体；`prefer` 按文件名指定 |
| `.set_style(**kwargs)` | 设置默认单元格样式 |
| `.set_header_row(rows, style)` | 将前 N 行设为表头，指定独立样式 |
| `.set_cell_style(row, col, **kwargs)` | 设置指定单元格的样式 |
| `.render()` | 渲染表格，返回 PIL `Image` |
| `.save(path)` | 渲染并保存 |

### `CellStyle`

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `font_size` | `None` | 字号，继承全局设置 |
| `bold` | `False` | 加粗 |
| `text_color` | `"black"` | 文字颜色 `"#RRGGBB"` / `"red"` / `(R,G,B)` |
| `bg_color` | `None` | 背景色，`None` 为透明 |
| `text_align` | `"center"` | `"left"` / `"center"` / `"right"` |
| `padding` | `6` | 内边距（像素） |
| `line_spacing` | `0` | 多行文字行间距（像素） |
| `border_width` | `1` | 边框宽度，`0` 为无边框 |
| `border_color` | `"black"` | 边框颜色 |

### `Cell`

| 参数 | 类型 | 说明 |
|------|------|------|
| `value` | `str` | 单元格文字内容 |
| `image` | `PIL.Image.Image \| None` | 单元格图片（优先级高于文字） |
| `rowspan` | `int` | 行合并数（默认 1） |
| `colspan` | `int` | 列合并数（默认 1） |
| `style` | `CellStyle \| None` | 单元格级样式 |

### `TableStyle`

| 参数 | 说明 |
|------|------|
| `cell` | 默认 `CellStyle`，所有单元格继承 |
| `header_rows` | 表头行数，默认 0 |
| `header` | 表头 `CellStyle` 覆盖 |
| `table_bg_color` | 整表背景色 |

### 辅助函数

`detect_font(prefer=None)` — 从 `piltable/fonts/` 目录解析字体，默认使用 `NOTO_SERIF_CJK`，返回 `(regular_path, bold_path)` 元组。指定 `prefer` 传入 `ChineseFont` 实例按文件名精确匹配；文件缺失时抛出 `FileNotFoundError`。

`ChineseFont` — 字体数据类，包含 `regular_filename` 和 `bold_filename` 字段。

`FontPreset` — 预设字体枚举，如 `FontPreset.NOTO_SERIF_CJK.value` 获取 `ChineseFont` 实例。

`compute_layout(data, col_widths, font_manager, style)` — 计算表格布局，返回 `Layout` 对象。

`render_table(layout)` — 根据布局渲染表格，返回 PIL `Image`。

---

## 许可

MIT
