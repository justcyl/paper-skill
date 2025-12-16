# Lumi ArXiv 论文处理系统 - 功能文件映射文档

本文档详细说明了 `ref/lumi` 目录中各个模块和文件的功能，便于在改进 ArxivPaperTranslator 时参考使用。

---

## 目录结构概览

```
ref/lumi/
├── shared/                     # 共享库（数据结构、工具函数、常量定义）
├── import_pipeline/            # 核心导入管线（最重要）
└── models/                     # AI 模型调用和提示词管理
```

---

## 1. shared/ - 共享库

这是整个系统的基础模块，定义了核心数据结构、常量、标签格式和通用工具函数。

### 1.1 核心数据结构

#### `ref/lumi/shared/lumi_doc.py` ⭐⭐⭐
**功能**: 定义所有文档相关的数据类（dataclass）

**核心数据结构**:

**文档级别**:
- `LumiDoc`: 完整文档表示
  - `sections`: 章节列表
  - `abstract`: 摘要
  - `references`: 参考文献列表
  - `footnotes`: 脚注列表
  - `concepts`: 关键概念列表
  - `summaries`: 多层级摘要
  - `metadata`: 论文元数据

**章节级别**:
- `LumiSection`: 章节（支持嵌套）
  - `heading`: 标题（包含层级和文本）
  - `contents`: 内容块列表
  - `sub_sections`: 子章节列表

**内容块级别**:
- `LumiContent`: 内容块（段落/列表/图片/表格）
  - `text_content`: 文本内容
  - `image_content`: 单图
  - `figure_content`: 图组（多个图片）
  - `html_figure_content`: HTML 表格/算法
  - `list_content`: 列表

**文本级别**:
- `TextContent`: 文本内容
  - `tag_name`: HTML 标签名（p, pre, code）
  - `spans`: Span 列表

- `LumiSpan`: 最小文本单元（通常是一句话）
  - `text`: 文本内容
  - `inner_tags`: 内嵌标签列表（公式、引用、加粗等）

**内嵌标签**:
- `InnerTag`: 内嵌标签
  - `tag_name`: 标签类型（InnerTagName 枚举）
  - `position`: 位置（start_index, end_index）
  - `metadata`: 额外信息（如引用 ID）
  - `children`: 嵌套的内嵌标签

- `InnerTagName`: 标签类型枚举
  - `MATH`: 行内数学公式 `$...$`
  - `MATH_DISPLAY`: 块级数学公式 `$$...$$`
  - `REFERENCE`: 文献引用 `\cite{...}`
  - `BOLD`, `ITALIC`, `STRONG`, `EM`, `UNDERLINE`: 格式标签
  - `CODE`: 代码标签
  - `CONCEPT`: 关键概念标注
  - `FOOTNOTE`: 脚注引用

**图像相关**:
- `ImageContent`: 单个图像
  - `latex_path`: LaTeX 中的路径
  - `storage_path`: 存储路径
  - `width`, `height`: 尺寸
  - `caption`: 图注（LumiSpan）

- `FigureContent`: 图组
  - `images`: 图像列表
  - `caption`: 总图注

**列表相关**:
- `ListContent`: 列表（有序/无序）
  - `list_items`: 列表项
  - `is_ordered`: 是否有序

- `ListItem`: 列表项
  - `spans`: 文本 Span 列表
  - `subListContent`: 嵌套子列表

**其他**:
- `LumiConcept`: 关键概念
- `LumiReference`: 参考文献
- `LumiFootnote`: 脚注
- `LumiAbstract`: 摘要
- `LumiSummaries`: 多层级摘要（章节/段落/句子）

**对应到 ArxivPaperTranslator**:
- 这是理解整个系统的关键
- 定义了文档的层次结构
- 可参考设计自己的数据结构（如翻译输出格式）

---

#### `ref/lumi/shared/types.py` ⭐⭐
**功能**: 定义元数据和状态相关的类型

**核心类型**:
- `ArxivMetadata`: ArXiv 论文元数据
  - `paper_id`: 论文 ID
  - `version`: 版本号
  - `authors`: 作者列表
  - `title`: 标题
  - `summary`: 摘要
  - `published_timestamp`: 发布时间
  - `updated_timestamp`: 更新时间

- `LoadingStatus`: 文档加载状态枚举
  - `WAITING`: 导入中
  - `SUMMARIZING`: 生成摘要中
  - `SUCCESS`: 成功
  - `ERROR_*`: 各种错误状态

- `ImageMetadata`: 图像元数据
  - `storage_path`: 存储路径
  - `width`, `height`: 尺寸

**对应到 ArxivPaperTranslator**:
- → `arxiv-downloader` 子代理（元数据结构）
- → 各子代理（状态管理）

---

### 1.2 标签和正则表达式

#### `ref/lumi/shared/import_tags.py` ⭐⭐⭐
**功能**: 定义所有 Lumi 特殊标签和正则表达式模式

**章节标签**:
```
[[l-tit]]...[/l-tit]]        # 标题
[[l-aut]]...[/l-aut]]        # 作者
[[l-abs]]...[/l-abs]]        # 摘要
[[l-con]]...[/l-con]]        # 正文
[[l-refs-start]]...[/l-refs-end]]  # 参考文献
[[l-footnotes-start]]...[/l-footnotes-end]]  # 脚注
```

**内容标签**:
```
[[l-ref-{id}]]...[[l-ref]]   # 单条参考文献
[[l-conc-{id}]]...[[l-conc-{id}]]  # 概念标注
[[l-cit-{id}]]               # 文献引用
[[l-image_{path}]]           # 图片
[[l-image_cap_{path}]]...[[l-image_cap_{path}]]  # 图注
[[l-fig-start-{id}]]...[[l-fig-end-{id}]]  # 图组
[[l-html_{id}]]...[[l-html_{id}]]  # HTML 表格/算法
[[l-foot-{id}]]              # 脚注标记
```

**正则表达式模式**:
- `MATH_DISPLAY_PATTERN`: 匹配 `$$...$$`
- `MATH_PATTERN`: 匹配 `$...$`
- `L_TITLE_PATTERN`: 匹配标题标签
- `IMAGE_AND_CAPTION_PATTERN`: 匹配图片+图注
- `FIGURE_PATTERN`: 匹配图组
- `TAG_DEFINITIONS`: 所有内嵌标签的定义列表

**对应到 ArxivPaperTranslator**:
- 理解模型输出格式的关键
- 可设计自己的标签系统（如翻译对照标签）

---

#### `ref/lumi/shared/constants.py` ⭐⭐
**功能**: 定义全局常量

**关键常量**:
```python
MAX_LATEX_CHARACTER_COUNT = 300000  # LaTeX 最大字符数
ARXIV_ID_MAX_LENGTH = 20
MAX_QUERY_LENGTH = 1000
PLACEHOLDER_PREFIX = "[[LUMI_PLACEHOLDER_"
PLACEHOLDER_SUFFIX = "]]"
EQUATION_PLACEHOLDER_PREFIX = "[[LUMI_EQUATION_"
```

**对应到 ArxivPaperTranslator**:
- 可参考设置自己的限制
- placeholder 前缀/后缀的标准定义

---

### 1.3 工具函数

#### `ref/lumi/shared/utils.py` ⭐⭐
**功能**: 通用工具函数

**核心函数**:
- `get_unique_id()`: 生成唯一 ID（8位16进制字符串）
  - 使用 nanoid 库
  - 用于为所有元素（Section, Content, Span 等）生成 ID

**对应到 ArxivPaperTranslator**:
- 可用于生成段落 ID、章节 ID 等

---

#### `ref/lumi/shared/string_utils.py` ⭐⭐
**功能**: 字符串处理工具

**核心函数**:
- `get_versioned_id(arxiv_id, version)`: 组合 ID 和版本（如 `2301.12345v2`）
- `get_id_and_version(versioned_id)`: 拆分版本化 ID
- `get_arxiv_versioned_id(metadata_id_link)`: 从 URL 提取 ID
- `extract_json_from_decorator(text)`: 从 ` ```json...``` ` 中提取 JSON
- `snake_to_camel()`, `camel_to_snake()`: 命名风格转换

**对应到 ArxivPaperTranslator**:
- → `arxiv-downloader` 子代理（ID 处理）
- JSON 提取可用于解析 AI 返回

---

#### `ref/lumi/shared/json_utils.py` ⭐
**功能**: JSON 序列化/反序列化工具

**核心函数**:
- `snake_to_camel()`: 将 Python snake_case 转为 JavaScript camelCase
- `camel_to_snake()`: 反向转换
- `convert_keys()`: 递归转换字典键的命名风格

**对应到 ArxivPaperTranslator**:
- 用于前后端数据交换

---

#### `ref/lumi/shared/prompt_utils.py` ⭐⭐
**功能**: 提示词构建工具

**核心函数**:
- `get_formatted_spans_list(spans)`: 将 Span 列表格式化为字符串
  - 格式：`{{ id: span_123, text: This is a sentence. }}`
  - 用于传递给 AI 模型

- `get_all_spans_from_doc(document)`: 从文档中提取所有 Span
  - 递归遍历所有章节、段落、列表、图注、参考文献
  - 用于生成摘要、回答问题等

- `get_json_from_response(response)`: 从模型输出解析 JSON
- `get_labels_from_response(response)`: 从模型输出解析标签列表

**对应到 ArxivPaperTranslator**:
- → `ai-term-translator` 子代理（构建提示词）
- 格式化函数可用于段落对照

---

### 1.4 API 定义

#### `ref/lumi/shared/api.py` ⭐
**功能**: 定义 API 请求/响应格式（用于问答系统，可跳过）

---

## 2. import_pipeline/ - 核心导入管线

这是最核心的模块，包含了从 ArXiv 下载、解析 LaTeX、处理图像、转换格式等完整流程。

### 2.1 主流程控制

#### `ref/lumi/import_pipeline/import_pipeline.py` ⭐⭐⭐
**完整路径**: `ref/lumi/import_pipeline/import_pipeline.py`

**功能**: 整个导入流程的主入口和协调者

**核心函数**:
- `import_arxiv_latex_and_pdf()`: 完整的导入流程
  1. 下载 PDF 和 LaTeX 源码
  2. 调用 Gemini 将 PDF+LaTeX 转为 Markdown
  3. 解析 Markdown 生成结构化文档（LumiDoc）
  4. 提取和处理图像

- `convert_model_output_to_lumi_doc()`: 将模型输出转为 LumiDoc
  - 调用 `preprocess_and_replace_figures()` 预处理图片
  - 调用 `markdown_utils.parse_lumi_import()` 解析标签
  - 调用 `convert_html_to_lumi.convert_to_lumi_sections()` 转换为层级结构

- `preprocess_and_replace_figures()`: **Placeholder 模式核心实现**
  - 找到所有 `[[l-image_...]]`、`[[l-fig-...]]`、`[[l-html_...]]` 标签
  - 替换为唯一 placeholder（如 `[[LUMI_PLACEHOLDER_abc123]]`）
  - 保存到 `placeholder_map`
  - 后续处理普通文本后再恢复

**关键处理步骤**:
1. `fetch_utils.fetch_pdf_bytes()` - 下载 PDF
2. `fetch_utils.fetch_latex_source()` - 下载 LaTeX
3. `latex_utils.extract_tar_gz()` - 解压
4. `latex_utils.find_main_tex_file()` - 找主文件
5. `latex_utils.inline_tex_files()` - 内联所有文件
6. `gemini.format_pdf_with_latex()` - 生成 Markdown
7. `convert_model_output_to_lumi_doc()` - 转为结构化文档
8. `image_utils.extract_images_from_latex_source()` - 提取图像

**对 ArxivPaperTranslator 的启示**:
- 完整的流程控制逻辑
- **Placeholder 模式是核心技术**
- 分阶段处理：下载 → 解析 → 转换 → 提取资源

---

### 2.2 文件下载与网络请求

#### `ref/lumi/import_pipeline/fetch_utils.py` ⭐⭐⭐
**完整路径**: `ref/lumi/import_pipeline/fetch_utils.py`

**功能**: 从 ArXiv 下载 PDF、LaTeX 源码和元数据

**核心函数**:
- `fetch_pdf_bytes(url)`: 下载 PDF 文件
  - 使用 requests 库
  - 返回字节流

- `fetch_latex_source(arxiv_id, version)`: 下载 LaTeX 源码包（.tar.gz）
  - URL: `https://arxiv.org/src/{arxiv_id}v{version}`
  - 检查 Content-Type 确保是 gzip

- `fetch_arxiv_metadata(arxiv_ids)`: 从 ArXiv API 获取元数据
  - API: `http://export.arxiv.org/api/query`
  - 解析 XML 响应
  - 返回 `ArxivMetadata` 列表

- `check_arxiv_license(arxiv_id)`: 检查论文许可证
  - 爬取摘要页面
  - 检查是否为 CC 协议

**特性**:
- 支持版本号（如 `2301.12345v2`）
- 检查 Content-Type 确保下载正确格式
- 处理 XML 响应解析元数据

**对应到 ArxivPaperTranslator**:
- → **arxiv-downloader** 子代理

---

#### `ref/lumi/import_pipeline/throttling.py` ⭐
**完整路径**: `ref/lumi/import_pipeline/throttling.py`

**功能**: API 调用速率限制

**核心函数**:
- `throttle_function()`: 装饰器，控制函数调用频率

**对应到 ArxivPaperTranslator**:
- 可用于控制 AI 翻译 API 的调用频率

---

### 2.3 LaTeX 处理

#### `ref/lumi/import_pipeline/latex_utils.py` ⭐⭐⭐
**完整路径**: `ref/lumi/import_pipeline/latex_utils.py`

**功能**: LaTeX 文件的解压、解析、合并和预处理

**核心函数**:
- `extract_tar_gz(source_bytes, destination_path)`: 解压 .tar.gz 文件
  - 使用 tarfile 模块
  - 从字节流直接解压

- `find_main_tex_file(source_path)`: 查找主 .tex 文件
  - 查找包含 `\documentclass` 的文件
  - 优先选择 main.tex 或 ms.tex
  - 处理多个候选文件的情况

- `inline_tex_files(main_file_path)`: **核心函数**
  - 递归内联 `\input{...}` 和 `\include{...}` 命令
  - 内联 `\bibliography{...}` 命令（查找 .bbl 或 .bib）
  - 可选：移除注释（`remove_comments=True`）
  - 可选：展开自定义命令（`inline_commands=True`）

**特性**:
- 自动识别 main.tex 或 ms.tex
- 处理嵌套的 `\input` 命令
- 查找 .bib 或 .bbl 文件
- 支持递归深度限制（避免死循环）
- 智能注释移除（区分行注释和行内注释）

**对应到 ArxivPaperTranslator**:
- → **arxiv-downloader** 子代理（解压和找主文件）
- → **latex-text-extractor** 子代理（文本提取前置处理）

---

#### `ref/lumi/import_pipeline/latex_inline_command.py` ⭐⭐
**完整路径**: `ref/lumi/import_pipeline/latex_inline_command.py`

**功能**: 展开 LaTeX 自定义命令定义

**核心功能**:
- 解析 `\newcommand`、`\DeclareRobustCommand`、`\def` 定义
- 展开命令使用，支持带参数的命令
- 处理可选参数和默认值
- 处理嵌套命令定义

**示例**:
```latex
% 定义
\newcommand{\R}{\mathbb{R}}
\newcommand{\norm}[1]{\|#1\|}

% 展开前
The space is $\R^n$ with $\norm{x}$.

% 展开后
The space is $\mathbb{R}^n$ with $\|x\|$.
```

**适用场景**:
- 很多论文定义了简写命令
- 展开后便于后续解析和翻译

**对应到 ArxivPaperTranslator**:
- → **latex-text-extractor** 子代理（简化 LaTeX 预处理）

---

### 2.4 图像处理

#### `ref/lumi/import_pipeline/image_utils.py` ⭐⭐⭐
**完整路径**: `ref/lumi/import_pipeline/image_utils.py`

**功能**: 从 LaTeX 源码中提取图像文件并转换格式

**核心函数**:
- `extract_images_from_latex_source()`: 主函数
  1. 根据 `image_contents` 中的 `latex_path` 查找实际文件
  2. 支持路径后缀匹配（如 `images/fig.png` 匹配任意深度）
  3. 自动转换 PDF 图片为 PNG（使用 pypdfium2）
  4. 获取图像尺寸（使用 PIL）
  5. 上传到云存储或本地保存

- `check_target_in_path(full_path, target)`: 灵活的路径匹配算法
  - 匹配路径后缀
  - 支持无扩展名（`fig` 可匹配 `fig.png` 或 `fig.pdf`）
  - 避免部分匹配（`my_fig.png` 不匹配 `fig.png`）

- `download_image_from_gcs(storage_path)`: 从云存储下载图像

**特性**:
- 支持无扩展名匹配（`fig` 可匹配 `fig.png` 或 `fig.pdf`）
- PDF 转 PNG 仅转换第一页
- 处理多页 PDF 警告
- 检测图像尺寸并更新到 `ImageContent`

**对应到 ArxivPaperTranslator**:
- → **image-processor** 子代理

---

### 2.5 Markdown 和 HTML 处理

#### `ref/lumi/import_pipeline/markdown_utils.py` ⭐⭐⭐
**完整路径**: `ref/lumi/import_pipeline/markdown_utils.py`

**功能**: Markdown 与 HTML 的相互转换，处理数学公式

**核心函数**:
- `parse_lumi_import(model_output_string)`: 解析 Lumi 特殊标签格式
  - 提取 `[[l-title]]`、`[[l-abstract]]`、`[[l-content]]`、`[[l-references]]` 等
  - 解析参考文献列表
  - 返回字典：`{'title': '...', 'abstract': '...', 'content': '...', 'references': [...]}`

- `markdown_to_html(markdown)`: Markdown → HTML
  - 使用 mistletoe 库
  - **关键**：保护数学表达式不被转换（使用 placeholder）
  - 应用 KaTeX 兼容性替换

- `extract_equations_to_placeholders(markdown)`: 提取公式为占位符
  - 识别 `$...$`（行内）和 `$$...$$`（块级）
  - 生成唯一 placeholder：`[[LUMI_EQUATION_abc123]]`
  - 返回 `(processed_markdown, equation_map)`

- `substitute_equation_placeholders(text, placeholder_map)`: 恢复公式

- `postprocess_content_text(text)`: 后处理文本
  - 恢复 `$` 符号（`\$` → `$`）
  - 移除未处理的 Lumi 标签

**KaTeX 兼容性**:
- 替换 `\normalfont` → `\text`
- 替换 `\mbox` → `\text`
- 移除 `\label{...}`

**对应到 ArxivPaperTranslator**:
- → **ai-term-translator** 子代理（处理 Markdown 翻译输出）
- → **enhanced-html-generator** 子代理（Markdown → HTML）
- **公式保护模式必须参考**

---

#### `ref/lumi/import_pipeline/convert_html_to_lumi.py` ⭐⭐⭐
**完整路径**: `ref/lumi/import_pipeline/convert_html_to_lumi.py`

**功能**: 将 HTML 转换为结构化的 LumiDoc 格式

**核心函数**:
- `convert_to_lumi_sections(html, placeholder_map)`: HTML → 分层的 LumiSection
  - 使用 BeautifulSoup 解析 HTML
  - **使用栈算法处理标题层级**（h1, h2, h3...）
  - 解析段落（p）、列表（ul, ol）、代码块（pre, code）
  - 替换 placeholder 为实际内容（图片、公式等）

- `convert_raw_output_to_spans(text)`: 文本 → LumiSpan 列表
  - 分句（调用 `tokenize.py`）
  - 识别内嵌标签（数学公式、引用、加粗等）
  - 生成唯一 ID

**栈算法示例**:
```python
# HTML:
# <h1>Introduction</h1>
# <p>Text 1</p>
# <h2>Background</h2>
# <p>Text 2</p>
# <h2>Method</h2>
# <p>Text 3</p>
# <h1>Conclusion</h1>
# <p>Text 4</p>

# 结果:
# Section (h1: Introduction)
#   ├─ Content: Text 1
#   ├─ SubSection (h2: Background)
#   │   └─ Content: Text 2
#   └─ SubSection (h2: Method)
#       └─ Content: Text 3
# Section (h1: Conclusion)
#   └─ Content: Text 4
```

**对应到 ArxivPaperTranslator**:
- → **enhanced-html-generator** 子代理（生成最终 HTML）

---

#### `ref/lumi/import_pipeline/convert_lumi_spans.py` ⭐⭐
**完整路径**: `ref/lumi/import_pipeline/convert_lumi_spans.py`

**功能**: 将原始文本转换为带标注的 Span 结构

**核心功能**:
- `parse_text_and_extract_inner_tags()`: 识别行内标签
  - 数学公式（`$...$`、`$$...$$`）
  - 引用（`\cite{...}`）
  - LaTeX 命令（`\textbf{...}`、`\emph{...}` 等）
  - HTML 标签（`<b>`、`<i>`、`<code>` 等）

- `create_lumi_spans()`: 文本分句并生成 Span
  - 调用 `tokenize.py` 分句
  - 为每个句子生成 Span，包含内嵌标签信息

**对应到 ArxivPaperTranslator**:
- → **enhanced-html-generator** 子代理（处理内嵌格式）

---

#### `ref/lumi/import_pipeline/convert_list_content.py` ⭐
**完整路径**: `ref/lumi/import_pipeline/convert_list_content.py`

**功能**: 处理有序和无序列表

**核心功能**:
- `get_list_content_from_tag()`: 解析 `<ul>` 和 `<ol>` 标签
- 支持嵌套列表

---

### 2.6 文本分句

#### `ref/lumi/import_pipeline/tokenize.py` ⭐⭐
**完整路径**: `ref/lumi/import_pipeline/tokenize.py`

**功能**: 智能分句（使用 NLTK）

**核心函数**:
- `tokenize_sentences(text, inner_tags)`: 将文本分成句子
  - 使用 NLTK punkt tokenizer
  - **特殊处理数学公式块**（避免在公式中间断句）
  - `_rejoin_split_sentences()`: 合并被错误拆分的句子

**示例**:
```python
# 输入
text = "The equation is $f(x) = x^2. This is important."
# 如果不处理，可能被错误分为：
# ["The equation is $f(x) = x^2.", "This is important."]  # 正确
# 或
# ["The equation is $f(x) = x^2. This is important."]  # 错误（公式内的点被误认为句尾）

# 通过 inner_tags 识别公式位置，确保不在公式中间断句
```

**特性**:
- 支持多语言（通过 `nltk_data` 目录）
- 数学公式感知（基于 `inner_tags`）

**对应到 ArxivPaperTranslator**:
- → **ai-term-translator** 子代理（段落级翻译需要准确分句）

---

### 2.7 摘要生成

#### `ref/lumi/import_pipeline/summaries.py` ⭐⭐⭐
**完整路径**: `ref/lumi/import_pipeline/summaries.py`

**功能**: 生成多层级摘要（句子、段落、章节）

**核心函数**:
- `generate_lumi_summaries()`: 总控制函数
  - 调用子函数生成各级摘要
  - 返回 `LumiSummaries` 对象

- `generate_span_summaries()`: 生成句子级摘要
  - 每个句子生成 1-6 词的标签
  - 批量处理（默认 batch_size=500）

- `generate_content_summaries()`: 生成段落级摘要
  - 每个段落生成 4-16 词的摘要
  - 批量处理（默认 batch_size=100）

- `generate_section_summaries()`: 生成章节级摘要
  - 每个章节生成 4-16 词的摘要
  - 批量处理（默认 batch_size=50）

- `_select_abstract_excerpt()`: 从摘要中选出最重要的一句话

**特性**:
- 批量处理（batch_size 可配置）
- 使用 Gemini 结构化输出（JSON Schema）
- 支持 Markdown 格式（加粗、公式）
- 相邻相关句子可共享相同标签

**Prompt 示例**:
```
You will be given a list of sentences! Your task is to label each sentence in 1-6 words or less, being as specific as possible. You can use markdown for formatting, like <b>bold</b>. For any equations or variables, make sure to use $...$ for any inline math.

Here are the sentences:
{ id: s1, text: Transformers are powerful models. }
{ id: s2, text: They use self-attention mechanisms. }
{ id: s3, text: This allows parallel computation. }

Please return the list as JSON objects with fields: id and label.
```

**对应到 ArxivPaperTranslator**:
- → **ai-term-translator** 子代理（生成 paragraph_summaries.json）

---

#### `ref/lumi/import_pipeline/personal_summary.py` ⭐⭐
**完整路径**: `ref/lumi/import_pipeline/personal_summary.py`

**功能**: 基于用户历史生成个性化摘要

**核心函数**:
- `get_personal_summary(doc, past_papers, api_key)`: 生成个性化总结
  - 输入当前论文 + 用户历史阅读论文
  - 输出针对用户背景的摘要

**对应到 ArxivPaperTranslator**:
- 可作为未来扩展功能

---

### 2.8 辅助工具

#### `ref/lumi/import_pipeline/import_utils.py`
**完整路径**: `ref/lumi/import_pipeline/import_utils.py`

**功能**: 通用辅助函数（如获取标签文本）

---

## 3. models/ - AI 模型调用

### 3.1 模型调用

#### `ref/lumi/models/gemini.py` ⭐⭐⭐
**完整路径**: `ref/lumi/models/gemini.py`

**功能**: 封装 Google Gemini API 调用

**核心函数**:
- `call_predict(query, model, api_key)`: 基础文本生成
  - 模型：gemini-2.5-flash（默认）
  - 温度：0（确定性输出）
  - 最大 token：4000

- `call_predict_with_image(prompt, image_bytes, model, api_key)`: 带图片的多模态调用
  - 支持 PNG 图片
  - 用于图像相关问题

- `call_predict_with_schema(query, response_schema, model, api_key)`: 结构化输出
  - 使用 Pydantic BaseModel 定义输出格式
  - Gemini 直接返回 JSON 对象
  - 自动类型检查和解析

- `format_pdf_with_latex(pdf_data, latex_string, concepts, model)`: **最重要**
  - 同时输入 PDF（字节流）+ LaTeX 源码（字符串）
  - 让 Gemini 输出格式化的 Markdown
  - 使用 ThinkingConfig（深度推理，budget=5000）
  - 识别 concepts（关键概念）
  - 停止序列：`[[l-references-end]]`

**特性**:
- 支持自定义 API Key
- 温度设为 0（确定性输出）
- 自动停止序列
- 捕获异常并返回 None

**对应到 ArxivPaperTranslator**:
- → **ai-term-translator** 子代理（调用翻译模型）
- 可参考多模态输入模式
- 结构化输出非常有用

---

#### `ref/lumi/models/api_config.py`
**完整路径**: `ref/lumi/models/api_config.py`

**功能**: API Key 配置

---

### 3.2 提示词管理

#### `ref/lumi/models/prompts.py` 和 `prompt_*.py` ⭐⭐⭐
**完整路径**: `ref/lumi/models/prompts.py` 等

**功能**: 集中管理所有提示词模板

**关键提示词**:
- `make_import_pdf_prompt()`: PDF 导入提示词（→ `format_pdf_with_latex`）
  - 要求模型按 Lumi 格式输出
  - 识别标题、作者、摘要、章节、参考文献
  - 标注 concepts

- `make_concept_extraction_prompt()`: 提取关键概念
- `make_personal_summary_prompt()`: 个性化摘要

**对应到 ArxivPaperTranslator**:
- → **ai-term-translator** 子代理（设计翻译提示词）
- → **reference-analyzer**、**formula-annotator** 等（设计特定任务提示词）

---

### 3.3 概念提取

#### `ref/lumi/models/extract_concepts.py` ⭐⭐
**完整路径**: `ref/lumi/models/extract_concepts.py`

**功能**: 从摘要中提取关键概念

**核心函数**:
- `extract_concepts(abstract)`: 调用 Gemini 提取关键术语
  - 输入：摘要文本
  - 输出：`List[LumiConcept]`
  - 使用结构化输出（JSON Schema）

- `annotate_concepts_in_place(spans, concepts)`: 在文本中标注概念位置
  - 在 Span 的 `inner_tags` 中添加 `CONCEPT` 标签

**使用场景**:
- 识别论文核心术语（如 "Transformer", "Self-Attention"）
- 在文本中高亮这些术语
- 生成术语表

**对应到 ArxivPaperTranslator**:
- → **ai-term-translator** 子代理（生成 terminology.json）
- → **symbol-extractor** 子代理（提取数学符号）

---

## 核心工作流对比

### Lumi 的流程
```
ArXiv ID
  ↓
[ref/lumi/import_pipeline/fetch_utils.py]
fetch_latex_source() + fetch_pdf_bytes()
  ↓
[ref/lumi/import_pipeline/latex_utils.py]
extract_tar_gz() → find_main_tex_file() → inline_tex_files()
  ↓
[ref/lumi/models/gemini.py]
format_pdf_with_latex() ← 输入 PDF + LaTeX，输出 Markdown
  ↓
[ref/lumi/import_pipeline/import_pipeline.py]
convert_model_output_to_lumi_doc()
  ├→ [ref/lumi/import_pipeline/markdown_utils.py] parse_lumi_import()
  ├→ [ref/lumi/import_pipeline/markdown_utils.py] markdown_to_html()
  ├→ [ref/lumi/import_pipeline/convert_html_to_lumi.py] convert_to_lumi_sections()
  └→ [ref/lumi/import_pipeline/image_utils.py] extract_images_from_latex_source()
  ↓
[ref/lumi/import_pipeline/summaries.py]
generate_lumi_summaries()
  ↓
LumiDoc（结构化文档）
```

### ArxivPaperTranslator 的流程（推荐改进）

```
ArXiv ID
  ↓
[参考 ref/lumi/import_pipeline/fetch_utils.py] arxiv-downloader
  ├→ 下载 PDF 和 LaTeX 源码
  ├→ 解压 tar.gz
  └→ 识别 main.tex
  ↓
[参考 ref/lumi/import_pipeline/latex_utils.py] latex-text-extractor
  ├→ 内联 \input 命令
  ├→ 展开自定义命令（参考 ref/lumi/import_pipeline/latex_inline_command.py）
  ├→ 移除注释
  └→ 按章节分割为 .txt 文件
  ↓
[参考 ref/lumi/models/gemini.py + ref/lumi/models/prompts.py] ai-term-translator
  ├→ 调用翻译 API（如 Claude/GPT）
  ├→ 保留 LaTeX 公式（参考 ref/lumi/import_pipeline/markdown_utils.py 的 placeholder 模式）
  ├→ 生成术语表（参考 ref/lumi/models/extract_concepts.py）
  ├→ 生成段落摘要（参考 ref/lumi/import_pipeline/summaries.py）
  └→ 生成段落对照（新功能）
  ↓
并行执行：
  ├→ [参考 ref/lumi/import_pipeline/image_utils.py] image-processor
  ├→ reference-analyzer（新，参考 ref/lumi/models/prompts.py 设计）
  ├→ formula-annotator（新，参考 ref/lumi/import_pipeline/convert_lumi_spans.py）
  └→ symbol-extractor（新，参考 ref/lumi/models/extract_concepts.py）
  ↓
[参考 ref/lumi/import_pipeline/convert_html_to_lumi.py + ref/lumi/import_pipeline/markdown_utils.py] enhanced-html-generator
  ├→ Markdown → HTML
  ├→ 注入 MathJax
  ├→ 生成多页面
  └→ 链接资源文件
  ↓
quality-checker
```

---

## 重点可复用的技术

### 1. Placeholder 模式 ⭐⭐⭐
**在哪里**: `ref/lumi/import_pipeline/import_pipeline.py` 的 `preprocess_and_replace_figures()`

**原理**:
1. 找到特殊元素（图片、公式、表格）
2. 替换为唯一 placeholder（如 `[[LUMI_PLACEHOLDER_abc123]]`）
3. 保存到 `placeholder_map`
4. 处理普通文本（翻译/转换）
5. 最后恢复 placeholder

**优势**:
- 保护特殊元素不被破坏
- 简化处理流程
- 支持嵌套

**应用到翻译**:
```python
# 翻译前
text = "The model uses $f(x) = \sum_{i=1}^n x_i$ for computation."

# Step 1: 提取公式 (使用 ref/lumi/import_pipeline/markdown_utils.py)
text_with_placeholder = "The model uses [[MATH_001]] for computation."
formula_map = {"[[MATH_001]]": "$f(x) = \sum_{i=1}^n x_i$"}

# Step 2: 翻译
translated = "该模型使用 [[MATH_001]] 进行计算。"

# Step 3: 恢复公式
final = "该模型使用 $f(x) = \sum_{i=1}^n x_i$ 进行计算。"
```

---

### 2. 结构化输出（JSON Schema） ⭐⭐⭐
**在哪里**: `ref/lumi/models/gemini.py` 的 `call_predict_with_schema()`

**原理**:
- 使用 Pydantic BaseModel 定义输出结构
- Gemini 直接返回 JSON 对象
- 自动类型检查和解析

**优势**:
- 避免解析错误
- 强类型保证
- 易于处理

**应用示例**:
```python
from pydantic import BaseModel
from typing import Dict

class TranslationOutput(BaseModel):
    chinese: str
    terminology: Dict[str, str]
    summary: str

result = gemini.call_predict_with_schema(
    prompt, response_schema=TranslationOutput
)
print(result.chinese)  # 直接访问字段
```

---

### 3. 多模态输入 ⭐⭐
**在哪里**: `ref/lumi/models/gemini.py` 的 `format_pdf_with_latex()`

**原理**:
- 同时输入 PDF（视觉）+ LaTeX（结构）
- 让模型综合两种信息
- 提高解析准确性

**应用到翻译**:
- 输入 LaTeX + 渲染后的 PDF
- 模型能看到公式的实际显示效果
- 更准确地理解上下文

---

### 4. 批量处理 + 分页 ⭐⭐
**在哪里**: `ref/lumi/import_pipeline/summaries.py` 的 batch_size

**原理**:
- 将大文档拆分为小批次
- 逐批调用 API
- 汇总结果

**优势**:
- 避免超出 token 限制
- 支持并行处理
- 便于错误恢复

---

### 5. 智能路径匹配 ⭐⭐
**在哪里**: `ref/lumi/import_pipeline/image_utils.py` 的 `check_target_in_path()`

**原理**:
- LaTeX 中的路径可能是相对的（如 `images/fig.png`）
- 实际文件可能在任意深度（如 `/tmp/source/subdir/images/fig.png`）
- 算法匹配路径后缀 + 支持无扩展名

**应用**:
- 查找图像文件
- 查找 .bib 文件
- 灵活的文件引用

---

## 推荐复用清单

### 必须参考（⭐⭐⭐）
1. `ref/lumi/shared/lumi_doc.py` - 核心数据结构定义
2. `ref/lumi/shared/import_tags.py` - 标签和正则表达式
3. `ref/lumi/shared/constants.py` - 常量定义
4. `ref/lumi/import_pipeline/fetch_utils.py` - 下载逻辑
5. `ref/lumi/import_pipeline/latex_utils.py` - LaTeX 预处理
6. `ref/lumi/import_pipeline/image_utils.py` - 图像提取和转换
7. `ref/lumi/import_pipeline/markdown_utils.py` - Markdown/HTML 转换 + 公式保护
8. `ref/lumi/import_pipeline/import_pipeline.py` - 整体流程控制和 placeholder 模式
9. `ref/lumi/models/gemini.py` - API 调用封装
10. `ref/lumi/models/prompts.py` - 提示词设计

### 建议参考（⭐⭐）
11. `ref/lumi/shared/prompt_utils.py` - 提示词工具
12. `ref/lumi/shared/string_utils.py` - 字符串处理
13. `ref/lumi/import_pipeline/summaries.py` - 摘要生成逻辑
14. `ref/lumi/import_pipeline/tokenize.py` - 智能分句
15. `ref/lumi/import_pipeline/convert_html_to_lumi.py` - HTML 解析
16. `ref/lumi/import_pipeline/latex_inline_command.py` - 自定义命令展开
17. `ref/lumi/models/extract_concepts.py` - 概念提取

### 可选参考（⭐）
18. `ref/lumi/import_pipeline/personal_summary.py` - 个性化摘要
19. `ref/lumi/import_pipeline/throttling.py` - 速率限制
20. `ref/lumi/shared/json_utils.py` - JSON 序列化工具

---

## 与 ArxivPaperTranslator 的映射

| Lumi 模块 | ArxivPaperTranslator 子代理 | 可复用内容 |
|-----------|---------------------------|----------|
| `ref/lumi/import_pipeline/fetch_utils.py` | arxiv-downloader | 下载逻辑、元数据获取 |
| `ref/lumi/import_pipeline/latex_utils.py` | arxiv-downloader, latex-text-extractor | 解压、找主文件、内联命令 |
| `ref/lumi/import_pipeline/latex_inline_command.py` | latex-text-extractor | 自定义命令展开 |
| `ref/lumi/models/gemini.py` + `ref/lumi/models/prompts.py` | ai-term-translator | 多模态输入、提示词设计 |
| `ref/lumi/import_pipeline/markdown_utils.py` | ai-term-translator, enhanced-html-generator | 公式保护、Markdown 转换 |
| `ref/lumi/import_pipeline/image_utils.py` | image-processor | 图像提取、格式转换、路径匹配 |
| `ref/lumi/import_pipeline/summaries.py` | ai-term-translator | 段落摘要生成 |
| `ref/lumi/models/extract_concepts.py` | ai-term-translator, symbol-extractor | 术语提取、标注 |
| `ref/lumi/import_pipeline/convert_html_to_lumi.py` | enhanced-html-generator | HTML 解析、层级结构 |
| `ref/lumi/import_pipeline/tokenize.py` | ai-term-translator | 智能分句 |
| `ref/lumi/shared/lumi_doc.py` | 所有子代理 | 数据结构设计参考 |
| `ref/lumi/shared/import_tags.py` | 所有子代理 | 标签格式设计 |
| `ref/lumi/shared/prompt_utils.py` | 所有 AI 子代理 | 提示词构建工具 |

---

## 改进建议

### 1. 翻译质量优化
- 参考 `ref/lumi/models/gemini.py` 的 `format_pdf_with_latex()` 多模态输入
- 同时提供 LaTeX 和渲染效果
- 使用结构化输出（JSON Schema）

### 2. 公式处理
- 完全采用 `ref/lumi/import_pipeline/markdown_utils.py` 的 placeholder 模式
- 不要让翻译 API 看到公式内容
- 翻译后精确恢复

### 3. 术语一致性
- 参考 `ref/lumi/models/extract_concepts.py` 的概念提取
- 先提取术语，再翻译
- 全文强制使用术语表

### 4. 批量处理
- 参考 `ref/lumi/import_pipeline/summaries.py` 的 batch 逻辑
- 支持断点续传
- 错误重试机制

### 5. 目录结构
- 参考 Lumi 的分层处理
- 每个阶段独立目录
- JSON 传递结构化数据

### 6. 数据结构
- 参考 `ref/lumi/shared/lumi_doc.py` 定义清晰的数据类
- 使用 dataclass 或 Pydantic BaseModel
- 分层设计：Document → Section → Content → Span

---

## 联系方式

如有疑问，请参考原始代码和测试文件（`*_test.py`）。

生成时间: 2025-12-16
