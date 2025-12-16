# ArXiv Paper Translator

一个简化高效的多智能体系统，用于自动下载 ArXiv 论文 LaTeX 源码、翻译成中文，并生成支持按需阅读的交互式 HTML 网页。

## 功能特性

- 🔍 **自动下载**：从 ArXiv 下载源码包和元数据（通用脚本）
- 🌐 **智能翻译**：LaTeX 转中文 Markdown，Agent 自动保护公式和引用
- 📊 **多层级摘要**：句子级（1-6字）、段落级（4-16字）、章节级（4-16字）
- 🖼️ **图像处理**：自动转换图像为 web 友好的 PNG 格式（通用脚本）
- 📄 **交互式网页**：悬停标签、段落折叠、章节导航

## 系统架构

本项目采用简化的多智能体架构，由一个主智能体协调 **5 个**专业子智能体完成任务：

1. **arxiv-downloader-plus** - 下载源码和元数据（调用 `scripts/download_arxiv.py`）
2. **latex-to-chinese-md** - 翻译 LaTeX 到中文 Markdown（Agent 自主）
3. **content-analyzer** - 生成多层级摘要（Agent 自主）
4. **resource-processor** - 处理图像（调用 `scripts/image_processing/process_images.py`）
5. **html-generator** - 生成交互式 HTML（Agent 自主）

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
├── 01_source/          # 原始源码
├── 02_translated/      # 翻译内容
├── 03_SUMMARIES/       # 多层级摘要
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

- **SKILL.md** - 主智能体指令，定义 5 步工作流程和质量标准
- **arch.md** - 系统架构文档，包含流程图和技术栈
- **.claude/agents/** - 各子智能体的详细说明文档
- **scripts/** - 通用 Python 脚本（下载、图像处理）

## 翻译质量

### 翻译策略

- ✅ **必须翻译**：标题、摘要、正文、图表标题
- ⚠️ **保持原样**：数学公式、LaTeX 命令、引用标记
- ❌ **不翻译**：参考文献、作者信息

### 多层级摘要

- **句子级**：1-6字标签，鼠标悬停显示
- **段落级**：4-16字摘要，段落折叠预览，加粗重要概念
- **章节级**：4-16字摘要，目录导航

## 示例输出

```
✓ ArXiv ID: 2301.12345
✓ 下载源码包: 3.2 MB
✓ 解压文件: 15 个
✓ 翻译内容: 8,945 词 → 13,356 字
✓ 生成摘要: 315 句子 / 87 段落 / 8 章节
✓ 处理图像: 14 个 (8.1 MB → 4.0 MB)
✓ 生成 HTML: 467 KB

📄 输出文件: output/arxiv_2301.12345/05_final/paper_translated.html
```

## HTML 页面特性

### 布局设计
- 📱 **现代双栏布局**：左侧论文正文（60%），右侧摘要侧边栏（40%）
- 📱 **响应式设计**：移动端自动切换为单栏布局
- 🎯 **Sticky 侧边栏**：滚动时摘要栏固定在视野中

### 交互功能
- 🖱️ **鼠标悬停高亮**：移到摘要卡片上时，左侧对应段落高亮
- 👆 **点击跳转**：点击摘要卡片，页面滚动到对应段落
- 🔄 **滚动同步**：页面滚动时，当前段落的摘要卡片自动高亮
- 📂 **侧边栏切换**：可隐藏/显示整个摘要侧边栏
- 🔝 **返回顶部**：快速返回页面顶部

### 视觉特性
- 📐 **MathJax 渲染**：完美显示数学公式
- 🎨 **现代卡片设计**：摘要以卡片形式展示，带阴影和悬停效果
- 🏷️ **关键词标签**：每个段落显示 5 个关键词标签
- ✨ **平滑动画**：高亮、滚动、切换都有流畅过渡动画
- 🖨️ **打印友好**：打印时自动优化布局

## 错误处理

系统提供完善的错误处理机制：

- **下载失败** - 自动重试 3 次
- **解析错误** - 回退到文本提取模式
- **翻译超时** - 支持断点续传
- **图像转换失败** - 保留原格式并标记

所有错误日志保存在 `metadata/agent_logs/` 目录。