# PilTable

**PilTable** 是一个基于 Pillow 的 Python 表格绘制库，专注于用简洁的 API 生成美观的表格图片。

---

## 🎯 为什么选择 PilTable？

Python 中要将表格渲染为图片，常见的方案依赖都非常沉重：

| 方案 | 依赖栈 |
|------|--------|
| HTML + CSS + 浏览器渲染 | `weasyprint` / `wkhtmltopdf` / `selenium` → 需要整个浏览器引擎 |
| matplotlib | 上百 MB 的科学计算栈 |
| reportlab | 庞大专业的 PDF 排版库 |
| **PilTable** | **仅需 Pillow（纯 Python 图片库）** |

**PilTable 只需要 `pip install pillow` 这一个依赖**，即可从二维数据直接渲染出表格图片，无需浏览器、无需排版引擎、无需任何系统级工具。

---

## 功能特性

-   **零依赖** — 仅依赖 Pillow，无浏览器、无系统工具
-   **合并单元格** — 支持 `rowspan` / `colspan`
-   **中文原生支持** — 自动检测系统中文字体
-   **自动换行** — 文字超出列宽时自动换行，行高自适应
-   **样式完整** — 自定义列宽、边框、背景色、文字颜色、内边距、对齐方式
-   **单元格样式** — 可单独指定任意单元格的背景、文字颜色、字号等
-   **粗体文字** — 自动加载粗体字体文件或模拟粗体；支持 ``**行内粗体**`` 标记
-   **表头样式** — 独立的表头行样式配置
-   **自动列宽** — 未指定列宽时自动适应内容
-   **链式 API** — 配置方法可链式调用，代码简洁
-   **低级 API** — 可直接操作 `Cell` / `Layout` 对象，灵活控制

## 安装

```bash
pip install pillow
# 下载 piltable/ 目录放到项目中使用即可（无需额外安装）
```

或者本地安装：

```bash
# 在项目根目录下
pip install -e .
```

## 快速开始

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()

data = [
    ["Name", "Age", "City", "Score"],
    ["Alice", 30, "New York", 95],
    ["Bob", 25, "Los Angeles", 88],
    ["Charlie", 35, "Chicago", 92],
]

PilTable(data) \
    .set_col_widths([120, 60, 140, 80]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#D0D0D0")) \
    .save("table.png")
```

![快速开始示例](examples/output_basic.png)

## 数据结构约定

`PilTable` 接受一个二维列表作为数据，有三种单元格式：

### 1. 普通单元格

直接写值（`str`、`int`、`float` 等），每个值占一个单元格：

```python
data = [
    ["列1", "列2", "列3"],
    ["A", "B", "C"],
]
```

### 2. 合并单元格

用 `(value, rowspan, colspan)` 元组表示合并范围，被合并占用的位置填 `None`：

```python
# "标题" 横跨 3 列
data = [
    [("标题", 1, 3)],
    ["A", "B", "C"],
]
```

```python
# "张三" 纵向跨越 3 行
data = [
    [("张三", 3, 1), "语文", "数学"],
    [None, "92", "88"],
    [None, "78", "95"],
]
```

### 3. 跨越多行多列

```python
data = [
    [("大单元格", 2, 2), "C"],
    [None, None, "D"],
]
```

### 4. 行内样式

用 `(value, CellStyle)` 元组为单元格直接指定样式，无需额外调用：

```python
data = [
    [("标题", CellStyle(bold=True, bg_color="blue", text_color="white")),
     "普通列"],
    ["Alice", 30],
]
```

合并单元格 + 样式：`(value, rowspan, colspan, CellStyle)`：

```python
data = [
    [("大标题", 1, 2, CellStyle(bg_color="#F0F0F0")), None],
    ["A", "B"],
]
```

### 5. 行内粗体

在单元格文本中用 `**xxx**` 包裹需要加粗的部分，其余文字保持正常：

```python
data = [
    ["状态", "说明"],
    ["完成", "项目已 **全部** 通过验收"],
    ["警告", "**注意**：磁盘空间不足"],
]
```

## API 参考

### `PilTable(data, style=None, col_widths=None)`

创建一个表格。`data` 是二维列表，`style` 是 `TableStyle` 对象，`col_widths` 是列宽列表（像素）。

#### 配置方法（均返回 self，可链式调用）

| 方法 | 说明 |
|------|------|
| `.set_col_widths(widths)` | 设置各列宽度（像素），列表长度必须等于列数 |
| `.set_font(path=None, size=14, bold_path=None)` | 设置字体。`path` 为 None 时自动检测中文字体 |
| `.set_style(**kwargs)` | 设置默认单元格样式（见 CellStyle 参数） |
| `.set_header_row(rows=1, style=None)` | 将前 N 行设为表头，可指定独立样式 |
| `.set_cell_style(row, col, **kwargs)` | 设置指定单元格的样式（见 CellStyle 参数） |
| `.render()` | 渲染表格，返回 PIL `Image` 对象 |
| `.save(path)` | 渲染并保存到文件 |

### `CellStyle`

单元格样式数据类，可用作 `set_style()` 的关键字参数或 `set_header_row(style=...)` 的参数：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `font_size` | `int \| None` | `None` | 字号，继承全局设置 |
| `bold` | `bool` | `False` | 是否加粗 |
| `text_color` | `str \| tuple` | `"black"` | 文字颜色，支持 `"#RRGGBB"`、`"red"`、`(R,G,B)` |
| `bg_color` | `str \| tuple \| None` | `None` | 背景色，None 为透明 |
| `text_align` | `str` | `"center"` | 对齐方式：`"left"` / `"center"` / `"right"` |
| `padding` | `int` | `6` | 内边距（像素） |
| `border_width` | `int` | `1` | 边框宽度，0 为无边框 |
| `border_color` | `str \| tuple` | `"black"` | 边框颜色 |

### `TableStyle`

表格级样式：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `cell` | `CellStyle` | 默认样式 | 所有单元格的默认样式 |
| `header_rows` | `int` | `0` | 表头行数 |
| `header` | `CellStyle \| None` | `None` | 表头样式覆盖 |
| `table_bg_color` | `str \| tuple \| None` | `None` | 整个表格的背景色 |

### 辅助函数

- `auto_detect_chinese_font()` — 自动检测系统中的中文字体，返回字体路径或 None

---

## 完整示例

### 1. 基础表格

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()

data = [
    ["Name", "Age", "City", "Score"],
    ["Alice", 30, "New York", 95],
    ["Bob", 25, "Los Angeles", 88],
    ["Charlie", 35, "Chicago", 92],
]

PilTable(data) \
    .set_col_widths([120, 60, 140, 80]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#D0D0D0")) \
    .save("output_basic.png")
```

![基础表格](examples/output_basic.png)

---

### 2. 合并单元格

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()
header_style = CellStyle(bold=True, bg_color="#E0E0E0")

# 行合并 (rowspan)
data_a = [
    [("Project Report", 1, 4)],
    ["Project", "Member", "Role", "Hours"],
    [("Alpha", 3, 1), "Alice", "PM", 120],
    [None, "Bob", "Dev", 160],
    [None, "Charlie", "QA", 80],
]

img_a = PilTable(data_a) \
    .set_col_widths([100, 100, 80, 80]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=header_style) \
    .set_style(padding=8) \
    .render()

# 列合并 (colspan)
data_b = [
    [("Employee Info", 1, 4)],
    ["Name", "Department", "Position", "Salary"],
    ["Alice", "Engineering", "Developer", "95K"],
    ["Bob", "Marketing", "Designer", "82K"],
]

img_b = PilTable(data_b) \
    .set_col_widths([100, 130, 110, 80]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=header_style) \
    .set_style(padding=8) \
    .render()

# 混合合并 (rowspan + colspan)
data_c = [
    [("Schedule", 1, 5)],
    ["Time", ("Room A", 1, 2), None, ("Room B", 1, 2), None],
    [None, "Session 1", "Session 2", "Session 1", "Session 2"],
    [("09:00-10:30", 2, 1), "Python", "Rust", "Go", "Java"],
    [None, "React", "Vue", "Docker", "K8s"],
]

img_c = PilTable(data_c) \
    .set_col_widths([100, 80, 80, 80, 80]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=header_style) \
    .set_style(padding=6, text_align="center") \
    .render()

img_a.save("output_merge_rowspan.png")
img_b.save("output_merge_colspan.png")
img_c.save("output_merge_mixed.png")
```

| rowspan（行合并） | colspan（列合并） | 混合合并 |
|:---:|:---:|:---:|
| ![行合并](examples/output_merge_rowspan.png) | ![列合并](examples/output_merge_colspan.png) | ![混合合并](examples/output_merge_mixed.png) |

---

### 3. 中文表格（复杂表头）

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()

data = [
    [("成绩单", 1, 5)],
    ["姓名", ("第一学期", 1, 2), None, ("第二学期", 1, 2), None],
    [None, "语文", "数学", "语文", "数学"],
    [("张三", 2, 1), 92, 88, 85, 90],
    [None, 78, 95, 82, 87],
    ["李四", 88, 76, 91, 84],
]

PilTable(data) \
    .set_col_widths([80, 70, 70, 70, 70]) \
    .set_font(font, size=14) \
    .set_header_row(2, style=CellStyle(bold=False, bg_color="#F0F0F0")) \
    .set_style(border_color="#333", padding=8, text_align="center") \
    .save("output_chinese.png")
```

![中文表格](examples/output_chinese.png)

---

### 4. 自定义样式

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()

# — 深色表头 —
PilTable([
    ["Status", "Task", "Priority", "Assignee"],
    ["Done", "Design Review", "High", "Alice"],
    ["In Progress", "Frontend Impl.", "Medium", "Bob"],
    ["Pending", "Testing", "Low", "Charlie"],
]) \
    .set_col_widths([100, 160, 100, 120]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white", padding=10)) \
    .set_style(border_color="#BDC3C7", border_width=1, padding=8) \
    .save("output_styling_dark.png")

# — 左对齐、无边框 —
PilTable([
    ["Item", "Description", "Price"],
    ["Widget A", "High quality aluminium widget", "$12.99"],
    ["Widget B", "Plastic variant with ergonomic design", "$8.49"],
    ["Widget C", "Premium titanium limited edition", "$29.99"],
]) \
    .set_col_widths([120, 260, 100]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#EEEEEE")) \
    .set_style(border_width=0, padding=10, text_align="left") \
    .save("output_styling_left.png")

# — 绿色主题 —
PilTable([
    ["#", "Fruit", "Color", "Price/kg"],
    ["1", "Apple", "Red", "$5"],
    ["2", "Banana", "Yellow", "$3"],
    ["3", "Grape", "Purple", "$8"],
    ["4", "Orange", "Orange", "$4"],
]) \
    .set_col_widths([40, 120, 120, 100]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#4CAF50", text_color="white")) \
    .set_style(border_color="#81C784", border_width=1, padding=8, text_align="center") \
    .save("output_styling_green.png")
```

| 深色主题 | 左对齐无边框 | 绿色主题 |
|:---:|:---:|:---:|
| ![深色表头](examples/output_styling_dark.png) | ![左对齐无边框](examples/output_styling_left.png) | ![绿色主题](examples/output_styling_green.png) |

---

### 5. 自动换行

文字超出列宽时自动换行，行高自适应；支持中文与英文的不同断词规则。

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()

# 英文自动换行（按单词断行）
data_en = [
    ["Short", "Medium length text", "Very long text that will wrap " * 4],
    ["A", "B", "C"],
]
PilTable(data_en) \
    .set_col_widths([60, 140, 200]) \
    .set_font(font, size=13) \
    .set_style(padding=6, text_align="left") \
    .save("output_wrapping_english.png")

# 中文自动换行（按字符断行）
data_cn = [
    ["短文本", "中等长度文本",
     "这是一段很长的中文文本用于测试自动换行功能在包含中文字符时的表现效果"],
    ["测试", "换行", "正常"],
]
PilTable(data_cn) \
    .set_col_widths([80, 150, 220]) \
    .set_font(font, size=13) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#F0F0F0")) \
    .set_style(padding=6, text_align="left") \
    .save("output_wrapping_chinese.png")
```

| 英文自动换行 | 中文自动换行 |
|:---:|:---:|
| ![英文换行](examples/output_wrapping_english.png) | ![中文换行](examples/output_wrapping_chinese.png) |

---

### 6. 三线表（学术论文风格 + 低级 API 使用）

三线表是学术论文中常用的表格格式，仅保留**顶线、表头线、底线**三条横线，无竖线、无数据行分隔线。

此示例展示 PilTable 的**低级 API**：手动构造 `Cell` 对象，调用 `compute_layout()` 和 `render_table()`，并在渲染后用 PIL 绘制自定义线条，充分发挥 PilTable 的灵活性和可扩展性。

```python
from PIL import Image, ImageDraw
from piltable import Cell, CellStyle, TableStyle, FontManager, auto_detect_chinese_font
from piltable import compute_layout, render_table

font = auto_detect_chinese_font()
fm = FontManager(font_path=font, size=13)

# 三线表：所有单元格关闭边框，手动绘制三条横线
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
top = layout.row_offsets[1]       # 表头底部
bot = layout.row_offsets[-1] - 1  # 表格底部
draw.line([(0, 0), (W, 0)], fill="black", width=2)      # 顶线（粗）
draw.line([(0, top), (W, top)], fill="black", width=1)  # 表头线（细）
draw.line([(0, bot), (W, bot)], fill="black", width=2)  # 底线（粗）

img.save("output_three_line.png")
```

![三线表](examples/output_three_line.png)

---

### 7. 单元格级样式

PilTable 支持两种方式为单个单元格指定样式。

**方式一：`set_cell_style()` 方法** — 创建表格后单独设置任意单元格：

```python
table = PilTable(data)
table.set_cell_style(0, 0, bg_color="yellow", bold=True)
table.set_cell_style(2, 1, text_color="red", font_size=16)
```

**方式二：行内声明** — 在数据中用 `(value, CellStyle)` 或 `(value, rowspan, colspan, CellStyle)` 元组：

```python
data = [
    [("Name", CellStyle(bold=True, bg_color="#3498DB", text_color="white")),
     ("Score", CellStyle(bold=True, bg_color="#3498DB", text_color="white"))],
    ["Alice", (95, CellStyle(bg_color="#FFF9C4"))],  # 高亮分数
]
```

#### 完整示例

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()

# 斑马纹（交替行背景）+ 状态颜色
data = [
    ["#", "Project", "Status", "Priority"],
    ["1", "Design Review", "Done", "High"],
    ["2", "Frontend Impl.", "In Progress", "Medium"],
    ["3", "Testing", "Pending", "Low"],
]

img = (
    PilTable(data)
    .set_col_widths([40, 160, 130, 100])
    .set_font(font, size=14)
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white"))
    .set_style(border_color="#BDC3C7", padding=8, text_align="center")
    # 斑马纹
    .set_cell_style(1, 0, bg_color="#EBF5FB").set_cell_style(1, 1, bg_color="#EBF5FB")
    .set_cell_style(1, 2, bg_color="#EBF5FB").set_cell_style(1, 3, bg_color="#EBF5FB")
    .set_cell_style(3, 0, bg_color="#EBF5FB").set_cell_style(3, 1, bg_color="#EBF5FB")
    .set_cell_style(3, 2, bg_color="#EBF5FB").set_cell_style(3, 3, bg_color="#EBF5FB")
    # 状态文字颜色
    .set_cell_style(1, 2, text_color="#27AE60")  # Done → 绿
    .set_cell_style(2, 2, text_color="#2980B9")  # In Progress → 蓝
    .set_cell_style(3, 2, text_color="#E74C3C")  # Pending → 红
    .render()
)
img.save("output_cell_style_zebra.png")
```

| 斑马纹 + 状态颜色 | 行内样式声明 | 合并单元格 + 样式 |
|:---:|:---:|:---:|
| ![斑马纹](examples/output_cell_style_zebra.png) | ![行内样式](examples/output_cell_style_inline.png) | ![合并+样式](examples/output_cell_style_merge.png) |

---

### 8. 行内粗体（** ** 标记）

在单元格文本中使用 `**xxx**` 包裹的文字会**自动渲染为粗体**，其余部分保持正常，类似 Markdown 的行内粗体语法。

适合需要强调部分关键词的场景（如状态标记、价格、警告信息等），无需为每个词单独设置单元格样式。

```python
data = [
    ["Item", "Description"],
    ["Laptop", "**15-inch**, 16GB RAM, 512GB SSD"],
    ["Mouse", "Wireless, **ergonomic** design"],
    ["Keyboard", "Mechanical **RGB** backlit"],
]
```

可与 `set_cell_style()` 叠加使用：

```python
PilTable(data)
    .set_col_widths([100, 220])
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#E67E22", text_color="white"))
    .set_cell_style(2, 1, text_color="#E67E22")   # 叠加单元格样式
    .save("table.png")
```

#### 完整示例

```python
from piltable import PilTable, CellStyle, auto_detect_chinese_font

font = auto_detect_chinese_font()

# 基础行内粗体：各种位置的 **bold**
data = [
    ["Format", "Example"],
    ["Bold at start", "**Important** notice"],
    ["Bold in middle", "This is **very** urgent"],
    ["Bold at end", "Read the **docs**"],
    ["Multiple bold", "**Error**: **disk** full"],
]

PilTable(data) \
    .set_col_widths([140, 260]) \
    .set_font(font, size=14) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#2C3E50", text_color="white")) \
    .set_style(padding=8, text_align="left") \
    .save("output_rich_basic.png")
```

| 基础行内粗体 | 粗体 + 单元格样式叠加 | 中文行内粗体 |
|:---:|:---:|:---:|
| ![基础行内粗体](examples/output_rich_basic.png) | ![粗体+样式](examples/output_rich_styled.png) | ![中文行内粗体](examples/output_rich_chinese.png) |

---

## 许可

MIT
