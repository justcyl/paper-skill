# ArXiv Paper Translator 工作流重构方案

## 重构目标

参考 Lumi 项目的设计理念和技术，将当前复杂的 9 步工作流简化为 6 步高效流程。

### 核心改进

1. **分离翻译和信息提取**: 将翻译和术语/摘要提取分为两个独立步骤
2. **Agent 自主处理**: 子代理自主完成任务，主代理只定义目标和验证流程
3. **Placeholder 模式**: 保护数学公式和特殊元素（参考 Lumi）
4. **减少I/O**: 从 9 个子代理减少到 6 个，大幅降低出错概率
5. **简化输入**: 只使用 LaTeX 源码，不需要 PDF

## 新工作流架构

```
ArXiv ID
  ↓
┌─────────────────────────────────────┐
│ 1. arxiv-downloader-plus            │
│    增强版下载器                       │
│    - 下载 LaTeX 源码                 │
│    - 预处理 LaTeX (内联、展开)        │
│    - 提取文件清单和元数据             │
│    - 输出: main_preprocessed.tex +  │
│            file_list.json           │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 2. latex-to-chinese-md              │
│    LaTeX 转中文 Markdown             │
│    - 输入: main_preprocessed.tex    │
│    - 目标: 翻译全文为中文            │
│    - 使用 Placeholder 保护公式       │
│    - 保留 LaTeX 格式                 │
│    - 输出: translated_full.md       │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 3. content-analyzer                 │
│    内容分析器（提取关键信息）         │
│    - 输入: translated_full.md       │
│    - 目标: 提取术语、段落对照、摘要   │
│    - 输出: terminology.json +       │
│            paragraph_mapping.json + │
│            paragraph_summaries.json │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 4. resource-processor (并行)        │
│    资源处理                          │
│    - 图像转换 (PDF→PNG)             │
│    - 图像优化                        │
│    - 输出: images/*.png +           │
│            image_mapping.json       │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 5. html-generator                   │
│    HTML生成                          │
│    - 解析 translated_full.md        │
│    - 整合图像资源                    │
│    - 注入 MathJax                   │
│    - 生成响应式 HTML                 │
│    - 输出: paper_translated.html    │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ 6. quality-checker                  │
│    质量检查                          │
│    - 验证翻译完整性                  │
│    - 检查公式完整性                  │
│    - 验证图像引用                    │
│    - 输出: quality_report.json      │
└─────────────────────────────────────┘
```

## 详细对比

### 当前工作流 (9 步)
```
1. arxiv-downloader        → 下载源码
2. latex-text-extractor    → 提取文本 ❌ 需要删除
3. ai-term-translator      → 翻译     ❌ 需要拆分
4. image-processor         → 图像处理
5. reference-analyzer      → 文献分析 ❌ 可选功能，暂时移除
6. formula-annotator       → 公式注解 ❌ 可选功能，暂时移除
7. symbol-extractor        → 符号提取 ❌ 可选功能，暂时移除
8. enhanced-html-generator → HTML生成
9. quality-checker         → 质量检查
```

### 新工作流 (6 步)
```
1. arxiv-downloader-plus   → 下载 + 预处理 (合并步骤1和2的预处理)
2. latex-to-chinese-md     → LaTeX翻译 (步骤3的翻译部分)
3. content-analyzer        → 信息提取 (步骤3的分析部分，新增独立)
4. resource-processor      → 资源处理 (简化步骤4)
5. html-generator          → HTML生成 (简化步骤8)
6. quality-checker         → 质量检查 (保持步骤9)
```

**步骤减少**: 9 → 6
**关键改变**:
- ❌ 删除: latex-text-extractor (预处理合并到步骤1)
- 🔄 拆分: ai-term-translator → latex-to-chinese-md + content-analyzer
- ❌ 移除: reference-analyzer、formula-annotator、symbol-extractor (可选功能)

## 核心子代理重构详情

### 1. arxiv-downloader-plus (增强版)

**职责**:
- 下载 LaTeX 源码
- 预处理 LaTeX（参考 `ref/lumi/import_pipeline/latex_utils.py`）
  - 内联 `\input{}` 和 `\include{}`
  - 展开自定义命令 `\newcommand{}`
  - 移除注释
- 查找图像文件
- 生成完整文件清单

**输入**: ArXiv ID

**输出**:
- `01_source/main_preprocessed.tex` (预处理后的完整 LaTeX)
- `01_source/file_list.json` (文件清单)
- `01_source/metadata.json` (论文元数据)

**参考代码** (提供给子代理参考，不强制使用):
- `ref/lumi/import_pipeline/fetch_utils.py` - 下载和元数据获取
- `ref/lumi/import_pipeline/latex_utils.py` - LaTeX 预处理

**Agent 目标定义**:
```
你的任务是下载 ArXiv 论文并预处理 LaTeX 源码。

目标:
1. 下载 LaTeX 源码包并解压
2. 查找主 .tex 文件
3. 内联所有 \input{} 和 \include{} 命令
4. 展开自定义命令 (\newcommand, \def 等)
5. 移除注释
6. 生成文件清单

验证流程:
- main_preprocessed.tex 存在
- file_list.json 包含所有图像文件路径
- metadata.json 包含标题、作者、摘要

参考函数 (可选):
- inline_tex_files(): 递归内联 \input 命令
- expand_newcommands(): 展开自定义命令
- remove_comments(): 移除 LaTeX 注释
```

---

### 2. latex-to-chinese-md (LaTeX 翻译器)

**职责**:
- 将预处理后的 LaTeX 翻译为中文 Markdown
- 使用 Placeholder 模式保护公式和图片
- 保留所有 LaTeX 格式标记
- 保持文档结构

**输入**:
- `01_source/main_preprocessed.tex`
- `01_source/file_list.json`

**输出**:
- `03_translated/translated_full.md` (完整翻译，中英文混合)

**参考技术** (提供给子代理参考):
- `ref/lumi/import_pipeline/markdown_utils.py` - 公式保护模式
- `ref/lumi/import_pipeline/import_pipeline.py` - Placeholder 模式

**Agent 目标定义**:
```
你的任务是将预处理后的 LaTeX 论文翻译为中文 Markdown。

目标:
1. 读取 main_preprocessed.tex
2. 使用 Placeholder 保护数学公式和图片引用
3. 翻译所有可翻译的文本为中文
4. 保留所有 LaTeX 格式标记 (\cite{}, \ref{}, \label{})
5. 保持章节结构
6. 术语一致性（技术术语首次出现标注英文）

必须保留的元素:
- 数学公式: $...$ 和 $$...$$
- 引用标记: \cite{key}, \ref{label}, \label{name}
- 图片引用: Figure~\ref{fig:xxx}
- LaTeX 命令: \textbf{}, \emph{} 等

输出格式:
# {中文标题}

## 摘要
{中文摘要}

## 1. 引言
{中文段落...}

验证流程:
- translated_full.md 存在
- 所有章节都已翻译
- 公式格式完整 ($ 和 $$ 配对)
- 引用标记保留 (\cite, \ref 等)

参考技术:
- Placeholder 模式: 将公式替换为 [[MATH_xxx]]，翻译后恢复
- 批量处理: 按章节分批翻译，避免 token 限制
- 术语表: 维护术语映射确保一致性
```

**关键技术说明** (不需要实现，供参考):

Placeholder 模式示例:
```python
# 参考 ref/lumi/import_pipeline/markdown_utils.py

# 原文
text = "The loss is $\mathcal{L}(\theta) = \sum_{i=1}^n \ell_i$."

# Step 1: 保护公式
text_protected = "The loss is [[MATH_abc123]]."
placeholder_map = {"[[MATH_abc123]]": "$\mathcal{L}(\theta) = \sum_{i=1}^n \ell_i$"}

# Step 2: 翻译
text_translated = "损失函数是 [[MATH_abc123]]。"

# Step 3: 恢复公式
text_final = "损失函数是 $\mathcal{L}(\theta) = \sum_{i=1}^n \ell_i$。"
```

---

### 3. content-analyzer (内容分析器，新增)

**职责**:
- 从翻译后的 Markdown 提取关键信息
- 生成术语表
- 生成段落级中英对照
- **生成多层级摘要**（句子、段落、章节）支持按需阅读

**输入**:
- `03_translated/translated_full.md`
- `01_source/main_preprocessed.tex` (原文)

**输出**:
- `03_translated/terminology.json` (术语表)
- `03_translated/paragraph_mapping.json` (段落对照)
- `03_translated/sentence_summaries.json` (句子级摘要，1-6词标签)
- `03_translated/paragraph_summaries.json` (段落级摘要，10-30字)
- `03_translated/section_summaries.json` (章节级摘要)

**参考技术** (提供给子代理参考):
- `ref/lumi/models/extract_concepts.py` - 概念提取
- `ref/lumi/import_pipeline/summaries.py` - **多层级摘要生成** ⭐
  - `generate_span_summaries()` - 句子级摘要（1-6词标签）
  - `generate_content_summaries()` - 段落级摘要（4-16词）
  - `generate_section_summaries()` - 章节级摘要
- `ref/lumi/import_pipeline/tokenize.py` - 智能分句

**Agent 目标定义**:
```
你的任务是从翻译后的文档中提取关键信息和生成多层级摘要。

目标:
1. 提取术语表
   - 识别所有技术术语
   - 生成中英对照
   - 统计使用频率

2. 生成段落对照
   - 将原文和译文按段落对齐
   - 生成段落 ID
   - 记录字数统计

3. 生成多层级摘要（参考 ref/lumi/import_pipeline/summaries.py）

   a) 句子级摘要 (sentence_summaries.json)
      - 为每个句子生成 1-6 词的标签
      - 用于鼠标悬停显示
      - 相邻相关句子可共享标签

   b) 段落级摘要 (paragraph_summaries.json)
      - 为每个段落生成 10-30 字的摘要
      - 提取 2-5 个关键词
      - 用于段落折叠/展开预览

   c) 章节级摘要 (section_summaries.json)
      - 为每个章节生成简短摘要（15-50字）
      - 用于目录导航

输入文件:
- translated_full.md (译文)
- main_preprocessed.tex (原文)

输出格式:

terminology.json:
{
  "terms": {
    "transformer": {
      "zh": "Transformer",
      "en": "transformer",
      "count": 87,
      "first_occurrence": "intro_p2"
    }
  }
}

paragraph_mapping.json:
{
  "sections": [
    {
      "section_id": "01_introduction",
      "section_title": "Introduction",
      "paragraphs": [
        {
          "para_id": "intro_p1",
          "english": "原文段落",
          "chinese": "翻译段落",
          "word_count_en": 34,
          "char_count_zh": 115
        }
      ]
    }
  ]
}

sentence_summaries.json:
{
  "summaries": [
    {
      "sentence_id": "intro_p1_s1",
      "para_id": "intro_p1",
      "section_id": "01_introduction",
      "label": "RNN主导地位",
      "label_length": 6
    },
    {
      "sentence_id": "intro_p1_s2",
      "para_id": "intro_p1",
      "section_id": "01_introduction",
      "label": "序列建模应用",
      "label_length": 6
    }
  ],
  "statistics": {
    "total_sentences": 245,
    "avg_label_length": 4
  }
}

paragraph_summaries.json:
{
  "summaries": [
    {
      "para_id": "intro_p1",
      "section_id": "01_introduction",
      "summary": "介绍RNN、LSTM在序列建模和机器翻译中的主导地位",
      "keywords": ["循环神经网络", "序列建模", "机器翻译"],
      "summary_length": 24
    }
  ],
  "statistics": {
    "total_paragraphs": 87,
    "avg_summary_length": 22
  }
}

section_summaries.json:
{
  "summaries": [
    {
      "section_id": "01_introduction",
      "section_title": "Introduction",
      "summary": "介绍序列建模的现状，引出Transformer模型作为新的架构方案",
      "word_count": 28,
      "paragraph_count": 5
    },
    {
      "section_id": "02_background",
      "section_title": "Background",
      "summary": "回顾注意力机制的发展历史和相关工作，为Transformer奠定理论基础",
      "word_count": 32,
      "paragraph_count": 8
    }
  ],
  "statistics": {
    "total_sections": 7,
    "avg_summary_length": 35
  }
}

验证流程:
- 5 个 JSON 文件都存在且格式正确
- 术语表包含 > 20 个术语
- 段落对照数量匹配（原文和译文段落数相同）
- 句子摘要：每个句子都有 1-6 词标签
- 段落摘要：每个段落都有 10-30 字摘要
- 章节摘要：每个章节都有摘要

参考技术:
- 智能分句: 避免在公式中间断句 (ref/lumi/import_pipeline/tokenize.py)
- 段落对齐: 使用相似度匹配
- 术语识别: 正则表达式 + AI 识别
- 批量生成摘要: 按批次处理，避免 token 限制 (ref/lumi/import_pipeline/summaries.py)
```

---

### 4. resource-processor (资源处理器)

**职责**:
- 图像格式转换 (PDF → PNG)
- 图像优化 (压缩大小)
- 生成图像映射

**输入**:
- `01_source/file_list.json`
- `01_source/**/*.pdf`, `*.png`, `*.jpg`

**输出**:
- `04_assets/images/*.png`
- `04_assets/image_mapping.json`

**参考代码** (提供给子代理参考):
- `ref/lumi/import_pipeline/image_utils.py` - 图像提取和转换

**Agent 目标定义**:
```
你的任务是处理论文中的所有图像文件。

目标:
1. 从 file_list.json 读取图像文件列表
2. 转换所有 PDF/EPS 图像为 PNG 格式
3. 优化图像大小（压缩，但保持清晰）
4. 生成图像映射文件

图像处理要求:
- PDF → PNG: 使用 pdf2image 或 ImageMagick
- 分辨率: 150-300 DPI
- 压缩: 单个图像 < 2MB
- 格式: PNG (支持透明)

输出格式:

image_mapping.json:
{
  "images": [
    {
      "original_path": "figures/architecture.pdf",
      "processed_path": "04_assets/images/architecture.png",
      "width": 800,
      "height": 600,
      "size_bytes": 145234
    }
  ]
}

验证流程:
- 所有图像都已转换
- image_mapping.json 存在且格式正确
- 图像文件可以正常打开
- 单个图像大小 < 2MB

参考工具:
- pdf2image: PDF 转换
- Pillow: 图像处理
- ImageMagick: 格式转换
```

---

### 5. html-generator (HTML 生成器)

**职责**:
- 解析 Markdown 为 HTML
- 整合图像资源
- 注入 MathJax
- 生成响应式网页

**输入**:
- `03_translated/translated_full.md`
- `03_translated/paragraph_mapping.json` (中英对照)
- `03_translated/sentence_summaries.json` (句子标签)
- `03_translated/paragraph_summaries.json` (段落摘要)
- `03_translated/section_summaries.json` (章节摘要)
- `04_assets/images/*.png`
- `04_assets/image_mapping.json`

**输出**:
- `05_final/paper_translated.html`

**参考代码** (提供给子代理参考):
- `ref/lumi/import_pipeline/markdown_utils.py` - Markdown 转 HTML
- `ref/lumi/import_pipeline/convert_html_to_lumi.py` - HTML 解析

**Agent 目标定义**:
```
你的任务是生成支持按需阅读的交互式 HTML 翻译页面。

目标:
1. 解析 Markdown 为 HTML
2. 替换图像引用为实际路径
3. 注入 MathJax 渲染数学公式
4. 添加响应式 CSS 样式
5. 实现多层级摘要展示功能

交互功能（按需阅读）:
a) 句子级交互
   - 鼠标悬停句子显示标签（来自 sentence_summaries.json）
   - 示例：悬停"Recurrent neural networks..."显示"RNN主导地位"

b) 段落级交互
   - 段落折叠/展开功能
   - 折叠时显示段落摘要（来自 paragraph_summaries.json）
   - 点击展开显示完整内容
   - 显示关键词标签

c) 章节级导航
   - 左侧/顶部目录
   - 显示章节摘要（来自 section_summaries.json）
   - 点击跳转到对应章节

d) 中英对照
   - 点击段落显示原文（来自 paragraph_mapping.json）
   - 或悬停显示原文片段

HTML 要求:
- 响应式设计（支持桌面和移动）
- MathJax 3.x 渲染公式
- 美观的学术风格
- 流畅的动画效果
- 返回顶部按钮

验证流程:
- paper_translated.html 存在
- 可以在浏览器中正常打开
- 数学公式正确渲染
- 图像正确显示
- 交互功能正常工作：
  * 句子悬停显示标签
  * 段落折叠/展开
  * 章节导航跳转
  * 中英对照切换
- 无 JavaScript 错误

技术栈:
- Markdown 解析: Python-Markdown 或 mistletoe
- MathJax CDN: https://cdn.jsdelivr.net/npm/mathjax@3/...
- JavaScript: 原生 JS 或简单库（实现交互）
- CSS 框架: 自定义响应式样式

参考设计:
- 参考 Lumi 的多层级展示方式
- Medium 风格的阅读体验
- 学术论文的清晰排版
```

---

### 6. quality-checker (质量检查器)

**职责**:
- 验证所有输出文件
- 检查翻译完整性
- 验证公式和图像

**输入**:
- 所有输出文件

**输出**:
- `metadata/quality_report.json`

**Agent 目标定义**:
```
你的任务是验证整个翻译流程的质量。

检查项:
1. 文件完整性
   - 所有必需文件存在
   - 文件大小合理
   - JSON 格式正确

2. 翻译质量
   - 章节数量匹配
   - 公式完整性 ($ 配对)
   - 引用标记保留

3. 图像处理
   - 图像文件存在
   - 图像引用正确

4. HTML 输出
   - HTML 语法正确
   - MathJax 正确配置
   - 图像路径正确

输出格式:

quality_report.json:
{
  "status": "success/warning/error",
  "checks": {
    "file_completeness": {
      "status": "pass",
      "details": "所有文件存在"
    },
    "translation_quality": {
      "status": "pass",
      "formula_count": 145,
      "formula_valid": true
    },
    "image_processing": {
      "status": "pass",
      "images_processed": 12
    }
  },
  "warnings": [],
  "errors": []
}

验证失败时:
- 输出详细错误信息
- 标记问题文件和位置
- 提供修复建议
```

---

## 目录结构变化

### 新目录结构

```
output/arxiv_[id]/
├── 01_source/
│   ├── main_preprocessed.tex      # 新增：预处理后的 LaTeX
│   ├── source_package.tar.gz      # 保留：原始压缩包
│   ├── file_list.json
│   └── metadata.json
│
├── 03_translated/                 # 删除 02_extracted
│   ├── translated_full.md         # 新增：完整翻译
│   ├── terminology.json
│   ├── paragraph_mapping.json
│   ├── sentence_summaries.json    # 新增：句子级摘要
│   ├── paragraph_summaries.json
│   └── section_summaries.json     # 新增：章节级摘要
│
├── 04_assets/
│   └── images/
│       ├── *.png
│       └── image_mapping.json
│
├── 05_final/
│   └── paper_translated.html      # 简化：单页 HTML
│
└── metadata/
    ├── quality_report.json
    └── agent_logs/                # 各子代理日志
        ├── downloader.log
        ├── translator.log
        ├── analyzer.log
        └── ...
```

**变化**:
- ❌ 删除 `02_extracted/` (不再需要独立的文本提取步骤)
- ❌ 不需要 `01_source/paper.pdf` (简化，不用多模态)
- ✅ 新增 `01_source/main_preprocessed.tex` (预处理后的完整 LaTeX)
- ✅ 新增 `03_translated/translated_full.md` (完整翻译)
- ❌ 删除 `03_translated/structure.json` (简化，不需要单独的结构文件)
- ❌ 删除 `04_assets/references/`, `formulas/`, `symbols/` (移除可选功能)
- ❌ 删除 4 个子页面 HTML (简化为单页)

---

## 实施步骤

### Phase 1: 准备和测试 (第1周)

1. **创建新的子代理配置**
   - [ ] 编写 `.claude/agents/arxiv-downloader-plus.md`
   - [ ] 编写 `.claude/agents/latex-to-chinese-md.md`
   - [ ] 编写 `.claude/agents/content-analyzer.md`
   - [ ] 简化 `.claude/agents/resource-processor.md`
   - [ ] 简化 `.claude/agents/html-generator.md`
   - [ ] 更新 `.claude/agents/quality-checker.md`

2. **编写辅助脚本参考文档** (供子代理参考，不强制实现)
   - [ ] `docs/latex_preprocessing_guide.md` (LaTeX 预处理技术)
   - [ ] `docs/placeholder_pattern_guide.md` (Placeholder 模式说明)
   - [ ] `docs/terminology_extraction_guide.md` (术语提取技术)

3. **测试单个组件**
   - [ ] 测试 LaTeX 预处理（下载器）
   - [ ] 测试翻译功能（翻译器）
   - [ ] 测试信息提取（分析器）

### Phase 2: 集成和优化 (第2周)

4. **更新主指令**
   - [ ] 修改 `SKILL.md` (新工作流)
   - [ ] 更新 `arch.md` (新架构图)
   - [ ] 更新 `README.md` (用户文档)

5. **端到端测试**
   - [ ] 选择 3-5 篇测试论文
   - [ ] 运行完整工作流
   - [ ] 对比旧版质量
   - [ ] 记录性能指标

6. **优化和修复**
   - [ ] 修复发现的 bug
   - [ ] 优化提示词
   - [ ] 调整批量处理策略

### Phase 3: 上线和文档 (第3周)

7. **完善文档**
   - [ ] 编写迁移指南
   - [ ] 更新所有示例
   - [ ] 添加故障排除指南

8. **性能对比报告**
   - [ ] 对比处理时间
   - [ ] 对比翻译质量
   - [ ] 对比出错率

---

## 预期效果

### 性能提升

| 指标 | 当前工作流 | 新工作流 | 改进 |
|------|-----------|---------|------|
| **子代理数量** | 9 个 | 6 个 | ↓ 33% |
| **文件 I/O 次数** | ~30 次 | ~18 次 | ↓ 40% |
| **预计处理时间** | 15-20 分钟 | 10-15 分钟 | ↓ 30% |
| **出错点** | 9 个 | 6 个 | ↓ 33% |
| **关键改进** | 串行处理多个任务 | 分离翻译和分析 | 更清晰 |

### 翻译质量提升

- ✅ **职责清晰**: 翻译和信息提取分离，各自专注核心任务
- ✅ **术语一致性**: 专门的分析器处理术语提取和标准化
- ✅ **公式完整性**: Placeholder 模式保护公式不被破坏
- ✅ **灵活性**: 可以独立改进翻译或分析环节

### 维护性提升

- ✅ **代码更简洁**: 减少 4 个子代理
- ✅ **流程更清晰**: 5 步线性流程
- ✅ **调试更容易**: 减少中间文件和状态
- ✅ **扩展更灵活**: 核心翻译逻辑集中在一个子代理

---

## 风险和缓解

### 风险1: Agent 自主处理的不确定性

**问题**: Agent 可能采用不同的实现方式

**缓解**:
- 提供清晰的目标定义和验证流程
- 提供参考代码和技术文档
- 在验证阶段严格检查输出格式

### 风险2: Placeholder 模式的复杂性

**问题**: Placeholder 替换和恢复可能出错

**缓解**:
- 编写完善的单元测试
- 参考 Lumi 的成熟实现
- 添加验证步骤检查 placeholder 完整性

### 风险3: 翻译和分析分离的协调

**问题**: 两个子代理需要协调处理段落对照

**缓解**:
- 翻译器输出完整的 Markdown，包含原文信息
- 分析器从 Markdown 和原始 LaTeX 提取对照
- 使用段落 ID 确保一致性

---

## 可选的未来增强功能

重构后，可以作为插件形式添加以下功能：

1. **reference-analyzer** (参考文献分析)
   - 作为可选的后处理步骤
   - 不阻塞主流程

2. **formula-annotator** (公式注解)
   - 生成独立的公式详解页面
   - 可选功能

3. **symbol-extractor** (符号提取)
   - 生成数学符号词典
   - 可选功能

4. **多页面 HTML 生成**
   - 生成主页面 + 子页面
   - 可选的输出格式

---

## 总结

这次重构的核心思想：

1. **职责分离**: 将翻译和信息提取分为两个独立步骤
2. **Agent 自主化**: 子代理自主完成任务，不预设具体实现
3. **简化输入**: 只使用 LaTeX 源码，不需要 PDF
4. **减少中间步骤**: 从 9 步简化到 6 步
5. **借鉴 Lumi 技术**: 使用 Placeholder 模式保护公式
6. **保持简洁**: 移除非核心功能，作为可选增强

**预期效果**:
- 处理时间减少 30%
- 出错率降低 33%
- 职责更清晰，更易维护
- Agent 模式带来更大灵活性
