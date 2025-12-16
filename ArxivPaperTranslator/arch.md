# ArXiv 论文翻译多智能体系统架构

## 高层架构图（High-level Architecture）

```mermaid
graph TB
    %% 用户界面
    subgraph UserInterface["用户界面"]
        direction LR
        WebUI["🌐 Web 应用<br/>上传 ArXiv ID"]
        CLI["💻 CLI 应用<br/>命令行模式"]
    end

    %% 用户请求
    UserRequest["📄 用户请求<br/>翻译 ArXiv 论文"]

    %% 多智能体系统
    subgraph MultiAgent["论文翻译多智能体系统"]
        direction TB

        %% 主智能体
        LeadAgent["<b>主智能体 Lead Agent</b><br/>(项目协调器)<br/><br/><b>工具集</b>: File I/O + Bash + MCP Tools + run_subagent + complete_task + Todolist"]

        %% 子智能体
        subgraph Subagents["子智能体"]
            direction LR
            S1["📥 源码下载<br/>ArXiv Downloader"]
            S2["📝 文本提取<br/>LaTeX Text Extractor"]
            S3["🌐 AI 翻译<br/>AI Term Translator"]
            S4["🖼️ 图像处理<br/>Image Processor"]
            S7["📚 文献分析<br/>Reference Analyzer"]
            S8["📐 公式注解<br/>Formula Annotator"]
            S9["🔣 符号提取<br/>Symbol Extractor"]
            S5["📄 HTML 生成<br/>Enhanced HTML Generator"]
            S6["✅ 质量检查<br/>Quality Checker"]
        end

        %% 文件系统
        Memory["💾 文件系统<br/>Memory<br/>output/arxiv_[id]/"]

        %% TODO管理
        TodoList["📝 TodoList<br/>任务管理"]
    end

    %% MCP工具层
    subgraph MCPTools["MCP 工具服务器 & 外部工具"]
        direction LR
        ArxivAPI["📚 ArXiv API<br/>源码下载"]
        ExaSearch["🌐 Exa Search<br/>Web搜索"]
        ImageMagick["🖼️ ImageMagick<br/>图像转换"]
        MathJax["📐 MathJax<br/>数学公式渲染"]
    end

    %% 连接关系
    UserInterface -->|用户请求| UserRequest
    UserRequest --> LeadAgent

    LeadAgent <--> S1
    LeadAgent <--> S2
    LeadAgent <--> S3
    LeadAgent <--> S4
    LeadAgent <--> S7
    LeadAgent <--> S8
    LeadAgent <--> S9
    LeadAgent <--> S5
    LeadAgent <--> S6

    LeadAgent <-->|读写| Memory
    LeadAgent <-->|维护| TodoList

    S1 -.调用.-> ArxivAPI
    S2 -.调用.-> ExaSearch
    S3 -.调用.-> ExaSearch
    S4 -.调用.-> ImageMagick
    S7 -.调用.-> ExaSearch
    S8 -.调用.-> MathJax
    S5 -.调用.-> MathJax

    LeadAgent -->|最终翻译文件| FinalOutput["📑 翻译后的 HTML 页面"]

    subgraph Templates["模板和配置"]
        direction LR
        HTMLTemplate["📄 HTML 模板"]
        CSSTemplate["🎨 CSS 样式"]
        TranslationGuide["📖 翻译指南"]
    end

    HTMLTemplate -->|加载模板| LeadAgent
    CSSTemplate -->|加载模板| LeadAgent
    TranslationGuide -->|加载指南| LeadAgent

    %% 样式定义
    style LeadAgent fill:#B3D4E8,stroke:#666,stroke-width:2px,color:#333
    style S1 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S2 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S3 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S4 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S5 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S6 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S7 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S8 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style S9 fill:#D4E8F0,stroke:#666,stroke-width:1px,color:#333
    style Memory fill:#E8E8E8,stroke:#666,stroke-width:1px,color:#333
    style ArxivAPI fill:#E8E8E8,stroke:#666,stroke-width:1px,color:#333
    style ExaSearch fill:#E8E8E8,stroke:#666,stroke-width:1px,color:#333
    style ImageMagick fill:#E8E8E8,stroke:#666,stroke-width:1px,color:#333
    style MathJax fill:#E8E8E8,stroke:#666,stroke-width:1px,color:#333

    style UserInterface fill:#F5F5F5,stroke:#999,stroke-width:1px
    style MultiAgent fill:#F5F5F5,stroke:#999,stroke-width:2px
    style MCPTools fill:#F5F5F5,stroke:#999,stroke-width:1px
    style Subagents fill:#FAFAFA,stroke:#CCC,stroke-width:1px
    style UserRequest fill:#FFF,stroke:#999,stroke-width:1px,color:#333
    style FinalOutput fill:#FFF,stroke:#999,stroke-width:1px,color:#333
```

## 工作流程序列图（Workflow Sequence Diagram）

```mermaid
sequenceDiagram
    actor User
    participant Lead as 主智能体<br/>Lead Agent
    participant Down as arxiv-downloader
    participant Extract as latex-text-extractor
    participant Trans as ai-term-translator
    participant Image as image-processor
    participant Ref as reference-analyzer
    participant Formula as formula-annotator
    participant Symbol as symbol-extractor
    participant HTML as enhanced-html-generator
    participant QC as quality-checker
    participant FS as 文件系统

    User->>Lead: 提供 ArXiv ID<br/>(例: 2301.12345)

    Lead->>Lead: 创建项目目录<br/>output/arxiv_2301.12345/

    Lead->>Down: 启动下载任务
    Down->>FS: 下载源码包
    Down->>FS: 解压文件
    Down->>FS: 生成 file_list.json
    Down-->>Lead: 完成 ✓

    Lead->>Extract: 启动文本提取任务
    Extract->>FS: 读取 main.tex
    Extract->>FS: 提取章节文本（保留 LaTeX 格式）
    Extract->>FS: 保存 sections_text.json
    Extract->>FS: 保存 metadata.json
    Extract-->>Lead: 完成 ✓

    Lead->>Trans: 启动 AI 翻译任务
    Trans->>Trans: 加载 AI 术语库（1800+ 术语）
    Trans->>Trans: 构建 DFA 匹配器
    loop 每个章节
        Trans->>FS: 读取章节内容
        Trans->>Trans: Claude 翻译（自动处理公式）
        Trans->>Trans: DFA 术语标准化
        Trans->>FS: 保存 section_*.md
        Trans->>FS: 保存段落映射和摘要
    end
    Trans->>FS: 保存 terminology.json
    Trans->>FS: 保存 paragraph_mapping.json
    Trans->>FS: 保存 paragraph_summaries.json
    Trans-->>Lead: 完成 ✓

    par 并行处理资源
        Lead->>Image: 启动图像处理任务
        Image->>FS: 读取图像文件
        Image->>Image: 转换为 PNG/JPG
        Image->>FS: 保存转换后图像
        Image->>FS: 保存 image_mapping.json
        Image-->>Lead: 完成 ✓
    and
        Lead->>Ref: 启动文献分析任务
        Ref->>FS: 读取 .bib 文件
        Ref->>Ref: 分析引用上下文
        Ref->>FS: 保存 reference_analysis.json
        Ref->>FS: 保存 citation_contexts.json
        Ref-->>Lead: 完成 ✓
    and
        Lead->>Formula: 启动公式注解任务
        Formula->>FS: 读取 section_*.md
        Formula->>Formula: 提取数学公式
        Formula->>FS: 保存 formula_index.json
        Formula->>FS: 保存 formula_annotations.json
        Formula-->>Lead: 完成 ✓
    and
        Lead->>Symbol: 启动符号提取任务
        Symbol->>FS: 读取 formula_index.json
        Symbol->>Symbol: 构建符号词典
        Symbol->>FS: 保存 symbol_glossary.json
        Symbol-->>Lead: 完成 ✓
    end

    Lead->>HTML: 启动 HTML 生成任务
    HTML->>FS: 读取所有翻译内容
    HTML->>FS: 读取图像/公式/文献映射
    HTML->>HTML: 生成主 HTML 页面
    HTML->>HTML: 生成公式详解页面
    HTML->>HTML: 生成图片详解页面
    HTML->>HTML: 生成参考文献页面
    HTML->>HTML: 生成数学符号速查页面
    HTML->>FS: 保存 paper_translated.html
    HTML->>FS: 保存 formulas_guide.html
    HTML->>FS: 保存 images_guide.html
    HTML->>FS: 保存 references.html
    HTML->>FS: 保存 math_glossary.html
    HTML-->>Lead: 完成 ✓

    Lead->>QC: 启动质量检查任务
    QC->>FS: 验证所有输出文件
    QC->>QC: 检查术语一致性
    QC->>QC: 验证 LaTeX 格式完整性
    QC->>FS: 保存 quality_report.json
    QC-->>Lead: 完成 ✓

    Lead->>User: 翻译完成！<br/>输出文件位置
```

## 数据流图（Data Flow Diagram）

```mermaid
graph LR
    %% 输入
    ArxivID["ArXiv ID<br/>2301.12345"]

    %% 阶段 1: 下载
    subgraph Stage1["阶段 1: 源码下载"]
        D1["下载源码包"]
        D2["解压文件"]
        D3["识别主文件"]
    end

    %% 中间文件 1
    F1["01_source/<br/>main.tex<br/>file_list.json"]

    %% 阶段 2: 解析
    subgraph Stage2["阶段 2: LaTeX 解析"]
        P1["识别文档结构"]
        P2["提取章节"]
        P3["解析元数据"]
    end

    %% 中间文件 2
    F2["02_parsed/<br/>document_structure.json<br/>sections.json"]

    %% 阶段 3: 内容提取
    subgraph Stage3["阶段 3: 内容提取"]
        E1["分离文本和公式"]
        E2["提取可翻译内容"]
        E3["建立公式索引"]
    end

    %% 中间文件 3
    F3["02_parsed/<br/>extractable_content.json<br/>math_formulas.json"]

    %% 阶段 4: 翻译
    subgraph Stage4["阶段 4: 章节翻译"]
        T1["翻译 Abstract"]
        T2["翻译 Section 1"]
        T3["翻译 Section N"]
    end

    %% 中间文件 4
    F4["03_translated/<br/>section_*.md<br/>captions.json"]

    %% 阶段 5: 图像处理
    subgraph Stage5["阶段 5: 图像处理"]
        I1["转换图像格式"]
        I2["优化图像大小"]
        I3["建立映射关系"]
    end

    %% 中间文件 5
    F5["04_assets/<br/>images/*.png<br/>image_mapping.json"]

    %% 阶段 6: HTML 生成
    subgraph Stage6["阶段 6: HTML 生成"]
        H1["组装内容"]
        H2["嵌入图像"]
        H3["配置 MathJax"]
    end

    %% 输出
    Output["05_final/<br/>paper_translated.html"]

    %% 连接关系
    ArxivID --> Stage1
    Stage1 --> F1
    F1 --> Stage2
    Stage2 --> F2
    F2 --> Stage3
    Stage3 --> F3
    F3 --> Stage4
    Stage4 --> F4
    F1 --> Stage5
    Stage5 --> F5
    F4 --> Stage6
    F5 --> Stage6
    Stage6 --> Output

    %% 样式
    style ArxivID fill:#FFE6E6,stroke:#666,stroke-width:2px
    style Output fill:#E6FFE6,stroke:#666,stroke-width:2px
    style F1 fill:#FFF9E6,stroke:#999,stroke-width:1px
    style F2 fill:#FFF9E6,stroke:#999,stroke-width:1px
    style F3 fill:#FFF9E6,stroke:#999,stroke-width:1px
    style F4 fill:#FFF9E6,stroke:#999,stroke-width:1px
    style F5 fill:#FFF9E6,stroke:#999,stroke-width:1px
```

## 子代理责任矩阵

| 子代理 | 主要职责 | 输入 | 输出 | 依赖工具 |
|-------|---------|------|------|---------|
| **arxiv-downloader** | 从 ArXiv 下载论文源码包并解压 | ArXiv ID | source_package.tar.gz<br/>main.tex<br/>file_list.json | wget/curl<br/>tar |
| **latex-text-extractor** | 从 LaTeX 中提取可翻译文本（简化处理） | main.tex | sections_text.json<br/>metadata.json | Python<br/>正则表达式 |
| **ai-term-translator** | 使用 AI 翻译 | sections_text.json | section_*.md<br/>terminology.json<br/>paragraph_mapping.json<br/>paragraph_summaries.json | Claude API |
| **image-processor** | 处理和转换图像为 web 格式 | file_list.json<br/>原始图像 | images/*.png<br/>image_mapping.json | ImageMagick<br/>pdf2image |
| **reference-analyzer** | 分析参考文献和引用上下文 | *.bib<br/>section_*.md | reference_analysis.json<br/>citation_contexts.json | Python<br/>BibTeX 解析器 |
| **formula-annotator** | 提取公式并生成注解 | section_*.md | formula_index.json<br/>formula_annotations.json | Python<br/>正则表达式<br/>MathJax |
| **symbol-extractor** | 提取数学符号并构建词典 | formula_index.json | symbol_glossary.json | Python<br/>符号识别库 |
| **enhanced-html-generator** | 生成完整的 HTML 翻译页面（主页面+4个子页面） | section_*.md<br/>image_mapping.json<br/>reference_analysis.json<br/>formula_index.json<br/>symbol_glossary.json | paper_translated.html<br/>formulas_guide.html<br/>images_guide.html<br/>references.html<br/>math_glossary.html | HTML 模板<br/>MathJax<br/>Jinja2 |
| **quality-checker** | 验证输出完整性和质量 | 所有输出文件 | quality_report.json | 验证脚本 |

## 技术栈

### 核心技术
- **编程语言**: Python 3.8+
- **AI 模型**: Claude Sonnet 4.5
- **LaTeX 处理**: pylatexenc, TexSoup
- **图像处理**: ImageMagick, pdf2image, Pillow
- **Web 生成**: Jinja2 模板引擎, MathJax 3.x

### 外部依赖
- **ArXiv API**: 下载论文源码
- **MCP 工具**: Exa Search（可选，用于参考资料搜索）
- **系统工具**: wget, tar, gunzip

### 数据格式
- **配置文件**: JSON
- **中间内容**: Markdown
- **最终输出**: HTML5 + CSS3

## 关键设计决策

1. **分阶段处理**: 将整个翻译流程分为 9 个独立阶段，每个阶段由专门的子代理负责
2. **文件系统作为通信机制**: 子代理之间通过标准化的 JSON 和 Markdown 文件交换数据
3. **数学公式保留**: LaTeX 公式在翻译过程中完整保留，由 MathJax 在前端渲染
4. **并行处理**: 图像处理、文献分析、公式注解和符号提取可并行执行，提高效率
5. **段落级对照**: 生成段落级中英文对照映射，支持双语悬停功能
6. **增强型输出**: 主文档配合 4 个专业子页面（公式、图片、文献、符号），提供全方位学习体验
7. **质量保证**: 独立的 quality-checker 子代理验证输出完整性
8. **增量更新**: 支持断点续传，大型论文可分批处理

## 可扩展性

系统设计支持以下扩展：
- 添加新的翻译语言（不仅限于中文）
- 支持双语对照模式（已实现段落级悬停功能）
- 导出为 PDF 格式
- 添加协作翻译功能（多 Agent 审校）
- 扩展公式注解系统（自动添加公式说明）
- 增强图像处理能力（图像标注、图表数据提取等）
