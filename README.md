# Markdown Browser

一个基于 **Flask** 的轻量级 Markdown 浏览器。
它会把当前目录当作内容根目录，自动：

* 浏览文件夹
* 列出 Markdown 文件
* 渲染 `.md` 页面
* 显示统一风格的面包屑导航
* 支持代码高亮
* 支持表格
* 支持数学公式渲染
* 提供动态粒子背景和卡片式目录界面

适合拿来做：

* 个人笔记站
* 本地知识库浏览器
* 静态 Markdown 文档展示
* 轻量博客原型

---

## 功能特性

### 1. Markdown 渲染

项目会自动读取当前目录下的 `.md` 文件，并使用 `python-markdown` 渲染成 HTML。

已启用的 Markdown 扩展包括：

* `extra`
* `fenced_code`
* `tables`
* `toc`
* `attr_list`
* `nl2br`
* `pymdownx.arithmatex`

这意味着它支持：

* 标题层级
* 代码块
* 表格
* 自动目录
* 属性列表
* 普通换行转 `<br>`
* LaTeX 数学公式

---

### 2. 数学公式支持

通过 `MathJax` 渲染数学公式。

支持：

* 行内公式：`$...$`
* 块级公式：`$$...$$`

适合写：

* 数学笔记
* 统计学公式
* 机器学习推导
* 金融公式
* 物理公式

---

### 3. 目录浏览

如果访问的是目录：

* 自动列出子目录
* 自动列出 `.md` 文件
* 隐藏以 `.` 开头的文件/目录
* 以卡片方式展示内容

其中：

* 文件夹显示为 `📁`
* Markdown 文件显示为 `📝`

---

### 4. 面包屑导航

无论是首页、目录页还是文章页，都会自动生成统一的面包屑导航。

特点：

* 首页始终作为导航起点
* 最后一级统一视为当前项
* 当前项不可点击
* Markdown 文件最后一级会自动去掉 `.md` 后缀

---

### 5. 前端视觉效果

页面使用了：

* Tailwind CSS
* highlight.js
* particles.js
* anime.js
* vanilla-tilt
* MathJax

视觉上是偏：

* 深色赛博风
* 霓虹发光标题
* 玻璃拟态内容区
* 动态粒子背景
* 卡片入场动画
* 鼠标倾斜效果

---

## 运行环境

### Python 版本

建议：

* Python 3.9+
* Python 3.10+
* Python 3.11+

---

## 依赖安装

先安装依赖：

```bash
pip install flask markdown pymdown-extensions
```

如果你还没有装这些前端资源，不用单独安装，因为它们是通过 CDN 加载的。

---

## 启动方式

在项目目录运行：

```bash
python app.py
```

默认监听：

```text
http://0.0.0.0:5000
```

本地浏览器打开：

```text
http://127.0.0.1:5000
```

---

## 目录结构建议

你的项目目录可以长这样：

```text
project/
├── app.py
├── README.md
├── index.md
├── notes/
│   ├── math.md
│   ├── finance.md
│   └── deep-learning.md
└── blog/
    ├── post1.md
    └── post2.md
```

程序会把 `app.py` 所在目录当作内容根目录，也就是：

```python
PUBLIC_HTML = os.path.dirname(os.path.abspath(__file__))
```

所以：

* 目录会被当作栏目
* `.md` 文件会被当作文章
* 其他非 `.md` 文件不会显示在列表中

---

## 访问逻辑

### 首页

访问：

```text
/
```

会显示当前目录下的所有子目录和 Markdown 文件。

### 目录页

访问某个子目录，例如：

```text
/notes/
```

会显示 `notes` 目录下的内容。

### Markdown 页面

访问某篇 Markdown 文件，例如：

```text
/notes/math.md
```

会渲染 Markdown 内容并展示为文章页。

---

## 安全限制

程序中有这段逻辑：

```python
full_path = os.path.normpath(os.path.join(PUBLIC_HTML, subpath))
if not full_path.startswith(PUBLIC_HTML):
    abort(404)
```

它的作用是阻止路径逃逸，避免访问根目录之外的内容。
也就是说，类似下面这种路径不会被允许：

```text
../../etc/passwd
```

这样可以避免最基础的目录穿越问题。

不过要注意，这种 `startswith()` 防护在某些边界情况下并不是最强做法。
如果后面要正式部署，建议进一步改成更严格的真实路径校验方案。

---

## Markdown 示例

### 普通标题

```md
# 一级标题
## 二级标题
### 三级标题
```

### 行内公式

```md
这是行内公式：$E = mc^2$
```

### 块级公式

```md
$$
\int_a^b f(x)\,dx
$$
```

### 代码块

````md
```python
def hello():
    print("hello world")
```
````

### 表格

```md
| Name | Value |
|------|------:|
| A    |  123  |
| B    |  456  |
```

---

## 代码结构说明

### `get_dir_info(subpath='')`

作用：

* 把访问路径映射到本地文件系统路径
* 检查是否越界
* 返回：

  * 绝对路径 `full_path`
  * 相对路径 `rel_path`

---

### `build_breadcrumbs(rel_path, is_file=False)`

作用：

* 统一生成面包屑数据
* 首页、目录页、文章页共用一套逻辑
* 最后一个面包屑统一不可点击

---

### `render_markdown(md_content: str)`

作用：

* 使用 `markdown.Markdown(...)` 渲染 Markdown
* 开启表格、代码块、目录、公式等扩展

---

### `browse(subpath)`

这是主路由：

```python
@app.route('/', defaults={'subpath': ''})
@app.route('/<path:subpath>')
```

它会根据访问路径判断当前是：

* Markdown 文件
* 目录
* 非法路径 / 不存在路径

然后分别渲染对应页面。

---

## 页面类型

### 1. Markdown 阅读页

如果访问目标是 `.md` 文件：

* 读取文件内容
* 渲染 Markdown
* 加载 highlight.js
* 加载 MathJax
* 显示文章内容
* 显示面包屑导航
* 显示动态粒子背景

---

### 2. 目录列表页

如果访问目标是目录：

* 扫描目录内容
* 过滤隐藏文件
* 只展示目录和 `.md`
* 使用卡片布局展示
* 使用动画和倾斜效果增强视觉表现

---

## 适合的使用场景

这个项目特别适合下面几类用途：

### 个人知识库

把一堆 Markdown 笔记分类放在不同目录下，直接浏览。

### 课程笔记网站

适合数学、CS、CFA、机器学习、量化、金融建模等内容展示。

### 本地文档查看器

不想上完整博客系统时，可以直接把 Markdown 当页面浏览。

### 原型博客

如果你只想快速做一个“能看”的 Markdown 站点，它很省事。
