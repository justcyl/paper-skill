# ArXiv Paper Translator

一个简化高效的多智能体系统，用于自动下载 ArXiv 论文 LaTeX 源码、翻译成中文，并生成支持按需阅读的交互式 HTML 网页。

## 功能特性

- 🔍 **自动下载+预处理**：从 ArXiv 下载源码包，内联文件、展开宏、移除注释
- 🌐 **智能翻译**：使用 Placeholder 保护公式，Claude 自动处理翻译
- 📊 **多层级摘要**：句子级（1-6词）、段落级（10-30字）、章节级（15-50字）
- 🖼️ **图像处理**：自动转换图像为 web 友好的 PNG 格式
- 📄 **交互式网页**：悬停标签、段落折叠、章节导航、中英对照
- ✅ **质量保证**：完整的质量检查机制

## 系统架构

本项目采用简化的多智能体架构，由一个主智能体协调 **6 个**专业子智能体完成任务：

1. **arxiv-downloader-plus** - 下载并预处理 LaTeX 源码
2. **latex-to-chinese-md** - 翻译 LaTeX 到中文 Markdown
3. **content-analyzer** - 提取术语和生成多层级摘要
4. **resource-processor** - 处理图像
5. **html-generator** - 生成交互式 HTML
6. **quality-checker** - 质量检查

详细架构说明请参见 [arch.md](arch.md)。

## 使用方法

### 基本用法

```
请翻译 ArXiv 论文 2301.12345
```

或

```
翻译这篇论文：https://arxiv.org/abs/2301.12345
```

### 高级选项

```
下载并翻译 ArXiv 论文 2301.12345 到中文。
跳过致谢部分，数学符号保持英文。
```

## 输出结构

```
output/arxiv_[arxiv_id]/
├── 01_source/          # 原始源码和预处理后的 LaTeX
├── 03_translated/      # 翻译内容和多层级摘要
├── 04_assets/          # 图像资源
├── 05_final/           # 最终交互式 HTML
└── metadata/           # 元数据和日志
```

最终输出文件：`05_final/paper_translated.html`

## 依赖要求

### Python 包
- `python >= 3.8`
- `requests >= 2.28.0`
- `markdown >= 3.4.0`
- `nltk >= 3.8.0`
- `pdf2image >= 1.16.0`
- `Pillow >= 9.0.0`

### 系统工具
- **ImageMagick** - 图像转换
- **Poppler** - PDF 处理（pdf2image 需要）
- **wget** 或 **curl** - 下载工具

### 安装依赖

```bash
# macOS
brew install imagemagick poppler

# Ubuntu/Debian
sudo apt-get install imagemagick poppler-utils

# Python 包
pip install -r requirements.txt

# NLTK 数据
python -c "import nltk; nltk.download('punkt')"
```

## 项目文件说明

- **SKILL.md** - 主智能体指令，定义 6 步工作流程和质量标准
- **arch.md** - 系统架构文档，包含流程图和技术栈
- **.claude/agents/** - 各子智能体的详细说明文档
- **templates/** - HTML 模板文件

## 翻译质量

### 翻译策略

- ✅ **必须翻译**：标题、摘要、正文、图表标题
- ⚠️ **保持原样**：数学公式、LaTeX 命令、引用标记
- ❌ **不翻译**：参考文献、作者信息

### 术语处理

- 技术术语首次出现标注英文，如："注意力机制（Attention Mechanism）"
- 专有名词保留英文，如："Transformer", "BERT"
- 自动提取术语表确保全文一致性

### 多层级摘要

- **句子级**：1-6词标签，鼠标悬停显示
- **段落级**：10-30字摘要，段落折叠预览
- **章节级**：15-50字摘要，目录导航

## 示例输出

```
✓ ArXiv ID: 2301.12345
✓ 下载源码包: 3.2 MB
✓ 解压文件: 15 个
✓ 解析文档: 7 章节, 8 图表
✓ 翻译内容: 8,945 词 → 13,356 字
✓ 处理图像: 14 个 (8.1 MB → 4.0 MB)
✓ 生成 HTML: 467 KB
✓ 质量检查: 通过 (8/8)

📄 输出文件: output/arxiv_2301.12345/05_final/paper_translated.html
```

## HTML 页面特性

- 📱 响应式设计，支持桌面和移动端
- 📐 MathJax 渲染数学公式
- 🎨 专业学术风格样式
- 🏷️ 句子悬停标签
- 📂 段落折叠/展开
- 🗂️ 章节导航目录
- 🔄 中英对照切换
- 🔝 返回顶部按钮
- 🖨️ 打印友好

## 错误处理

系统提供完善的错误处理机制：

- **下载失败** - 自动重试 3 次
- **解析错误** - 回退到文本提取模式
- **翻译超时** - 支持断点续传
- **图像转换失败** - 保留原格式并标记

所有错误日志保存在 `metadata/agent_logs/` 目录。