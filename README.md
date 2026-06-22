# PilTable

**PilTable** 是一个基于 Pillow 的 Python 表格绘制库，专注于用简洁的 API 生成美观的表格图片。

## 功能特性

-   **合并单元格** — 支持 `rowspan` / `colspan`
-   **中文原生支持** — 自动检测系统简体中文字体
-   **自动换行** — 文字超出列宽时自动换行，行高自适应
-   **样式完整** — 自定义列宽、边框、背景色、文字颜色、内边距、对齐方式
-   **粗体文字** — 自动加载粗体字体文件或模拟粗体
-   **表头样式** — 独立的表头行样式配置
-   **自动列宽** — 未指定列宽时自动适应内容
-   **链式 API** — 配置方法可链式调用，代码简洁

## 安装

```bash
pip install pillow
# 下载 pil_table/ 目录放到项目中使用即可（无需额外安装）
```

或者本地安装：

```bash
# 在项目根目录下
pip install -e .
```

## 快速开始

```python
from pil_table import PilTable, auto_detect_chinese_font

data = [
    ["姓名", "年龄", "城市", "分数"],
    ["张三", 30, "北京", 95],
    ["李四", 25, "上海", 88],
    ["王五", 35, "广州", 92],
]

PilTable(data) \
    .set_col_widths([100, 60, 100, 70]) \
    .set_font(auto_detect_chinese_font(), size=14) \
    .set_header_row(1) \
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

## 完整示例

### 1. 基础表格

```python
from pil_table import PilTable, CellStyle

data = [
    ["Name", "Age", "City", "Score"],
    ["Alice", 30, "New York", 95],
    ["Bob", 25, "Los Angeles", 88],
    ["Charlie", 35, "Chicago", 92],
]

PilTable(data) \
    .set_col_widths([120, 60, 140, 80]) \
    .set_header_row(1, style=CellStyle(bold=True, bg_color="#D0D0D0")) \
    .save("output_basic.png")
```

### 2. 合并单元格

```python
from pil_table import PilTable

data = [
    [("Project Report", 1, 4)],
    ["Project", "Member", "Role", "Hours"],
    [("Alpha", 3, 1), "Alice", "PM", 120],
    [None, "Bob", "Dev", 160],
    [None, "Charlie", "QA", 80],
]

PilTable(data) \
    .set_col_widths([100, 100, 80, 80]) \
    .set_header_row(1) \
    .save("output_merge.png")
```

### 3. 中文表格（复杂表头）

```python
from pil_table import PilTable, CellStyle, auto_detect_chinese_font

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

### 4. 自定义样式

```python
from pil_table import PilTable, CellStyle

header_style = CellStyle(
    bold=True,
    bg_color="#2C3E50",
    text_color="white",
    padding=10,
)

data = [
    ["Status", "Task", "Priority", "Assignee"],
    ["Done", "Design Review", "High", "Alice"],
    ["In Progress", "Frontend", "Medium", "Bob"],
    ["Pending", "Testing", "Low", "Charlie"],
]

PilTable(data) \
    .set_col_widths([100, 160, 100, 120]) \
    .set_font(size=14) \
    .set_header_row(1, style=header_style) \
    .set_style(border_color="#BDC3C7", border_width=1, padding=8) \
    .save("output_styling.png")
```

## 许可

MIT
