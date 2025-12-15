# ArXiv Paper Translator

一个简化高效的多智能体系统，用于自动下载 ArXiv 论文 LaTeX 源码、翻译成中文，并生成美观的 HTML 网页。

## 功能特性

- 🔍 **自动下载**：从 ArXiv 下载论文源码包
- 📝 **简化提取**：直接提取 LaTeX 文本，保留格式
- 🌐 **智能翻译**：Claude 自动处理行内公式、引用等
- 🖼️ **图像处理**：自动转换图像为 web 格式
- 📄 **精美网页**：生成响应式 HTML 页面
- ✅ **质量保证**：完整的质量检查机制

## 设计理念

### 简化处理，信任 Claude 的能力

- ❌ **不需要**：复杂的占位符替换机制
- ❌ **不需要**：繁琐的公式分离和还原
- ✅ **依赖**：Claude 能正确理解和保留 LaTeX 格式
- ✅ **依赖**：Claude 能识别行内公式 `$...$`、引用 `\cite{}` 等
- ✅ **增强**：术语一致性管理

## 系统架构

本项目采用简化的多智能体架构，由一个主智能体协调 **6 个**专业子智能体完成任务：

1. **arxiv-downloader** - 下载并解压源码
2. **latex-text-extractor** - 提取可翻译文本（简化处理）
3. **ai-term-translator** - 专业翻译，保持术语一致性
4. **image-processor** - 处理图像
5. **html-generator** - 生成 HTML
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
├── 01_source/          # 原始源码
├── 02_extracted/       # 提取的文本（保留 LaTeX 格式）
├── 03_translated/      # 翻译内容（含 AI 术语映射）
├── 04_assets/          # 图像资源
├── 05_final/           # 最终 HTML
└── metadata/           # 元数据和日志
```

最终输出文件：`05_final/paper_translated.html`

## 依赖要求

### Python 包
- `python >= 3.8`
- `requests >= 2.28.0`
- `beautifulsoup4 >= 4.11.0`
- `markdown >= 3.4.0`
- `pdf2image >= 1.16.0`
- `Pillow >= 9.0.0`

### 系统工具
- **ImageMagick** - 图像转换
- **Ghostscript** - EPS/PDF 处理
- **wget** 或 **curl** - 下载工具

### 安装依赖

```bash
# macOS
brew install imagemagick ghostscript

# Ubuntu/Debian
sudo apt-get install imagemagick ghostscript

# Python 包
pip install -r requirements.txt
```

## 项目文件说明

- **CLAUDE.md** - 主智能体指令，定义工作流程和质量标准
- **arch.md** - 系统架构文档，包含流程图和技术栈
- **.claude/agents/** - 各子智能体的详细说明文档

## 翻译质量

### 翻译策略

- ✅ **必须翻译**：标题、摘要、正文、图表标题
- ⚠️ **保持原样**：数学公式、LaTeX 命令、引用标记
- ❌ **不翻译**：参考文献、作者信息

### 术语处理

- 技术术语首次出现标注英文，如："注意力机制（Attention Mechanism）"
- 专有名词保留英文，如："Transformer", "BERT"
- 维护术语表确保全文一致性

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
- 🔝 返回顶部按钮
- 📑 自动生成目录
- 🖨️ 打印友好

## 错误处理

系统提供完善的错误处理机制：

- **下载失败** - 自动重试 3 次
- **解析错误** - 回退到文本提取模式
- **翻译超时** - 支持断点续传
- **图像转换失败** - 保留原格式并标记

所有错误日志保存在 `metadata/agent_logs/` 目录。

## 高级特性（未来）

- [ ] 双语对照模式
- [ ] PDF 导出
- [ ] 术语库管理
- [ ] 增量翻译（支持恢复）
- [ ] 多语言支持（不仅限于中文）

## 参考项目

本项目架构参考了 [PatentWriterAgent](../PatentWriterAgent/)，采用类似的多智能体协作模式。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

---

**开发者**: Claude Code
**版本**: 1.0.0
**更新日期**: 2024-01-15
