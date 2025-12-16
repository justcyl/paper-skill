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
            S1["📥 源码下载+预处理<br/>ArXiv Downloader Plus"]
            S2["🌐 LaTeX翻译<br/>LaTeX to Chinese MD"]
            S3["📊 内容分析<br/>Content Analyzer"]
            S4["🖼️ 图像处理<br/>Resource Processor"]
            S5["📄 HTML 生成<br/>HTML Generator"]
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
    LeadAgent <--> S5
    LeadAgent <--> S6

    LeadAgent <-->|读写| Memory
    LeadAgent <-->|维护| TodoList

    S1 -.调用.-> ArxivAPI
    S2 -.调用.-> ExaSearch
    S3 -.调用.-> ExaSearch
    S4 -.调用.-> ImageMagick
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
    participant Down as arxiv-downloader-plus
    participant Trans as latex-to-chinese-md
    participant Analyze as content-analyzer
    participant Resource as resource-processor
    participant HTML as html-generator
    participant QC as quality-checker
    participant FS as 文件系统

    User->>Lead: 提供 ArXiv ID<br/>(例: 2301.12345)

    Lead->>Lead: 创建项目目录<br/>output/arxiv_2301.12345/

    Lead->>Down: 启动下载+预处理任务
    Down->>FS: 下载源码包
    Down->>FS: 解压文件
    Down->>FS: 内联 \input 文件
    Down->>FS: 展开 \newcommand
    Down->>FS: 移除注释
    Down->>FS: 生成 main_preprocessed.tex
    Down->>FS: 生成 file_list.json, metadata.json
    Down-->>Lead: 完成 ✓

    Lead->>Trans: 启动 LaTeX 翻译任务
    Trans->>FS: 读取 main_preprocessed.tex
    Trans->>Trans: 使用 Placeholder 保护公式
    Trans->>Trans: Claude 翻译为中文 Markdown
    Trans->>Trans: 恢复公式
    Trans->>FS: 保存 translated_full.md
    Trans-->>Lead: 完成 ✓

    Lead->>Analyze: 启动内容分析任务
    Analyze->>FS: 读取 translated_full.md
    Analyze->>FS: 读取 main_preprocessed.tex
    Analyze->>Analyze: 提取术语表
    Analyze->>Analyze: 生成段落对照
    Analyze->>Analyze: 生成句子级摘要（1-6词）
    Analyze->>Analyze: 生成段落级摘要（10-30字）
    Analyze->>Analyze: 生成章节级摘要（15-50字）
    Analyze->>FS: 保存 terminology.json
    Analyze->>FS: 保存 paragraph_mapping.json
    Analyze->>FS: 保存 sentence_summaries.json
    Analyze->>FS: 保存 paragraph_summaries.json
    Analyze->>FS: 保存 section_summaries.json
    Analyze-->>Lead: 完成 ✓

    Lead->>Resource: 启动图像处理任务
    Resource->>FS: 读取 file_list.json
    Resource->>FS: 读取原始图像
    Resource->>Resource: 转换 PDF/EPS → PNG
    Resource->>Resource: 优化图像大小
    Resource->>FS: 保存转换后图像
    Resource->>FS: 保存 image_mapping.json
    Resource-->>Lead: 完成 ✓

    Lead->>HTML: 启动 HTML 生成任务
    HTML->>FS: 读取 translated_full.md
    HTML->>FS: 读取所有 JSON 文件
    HTML->>HTML: Markdown → HTML
    HTML->>HTML: 整合多层级摘要
    HTML->>HTML: 注入交互功能
    HTML->>HTML: 配置 MathJax
    HTML->>FS: 保存 paper_translated.html
    HTML-->>Lead: 完成 ✓

    Lead->>QC: 启动质量检查任务
    QC->>FS: 验证所有输出文件
    QC->>QC: 检查文件完整性
    QC->>QC: 验证 JSON 格式
    QC->>QC: 检查公式配对
    QC->>QC: 验证摘要完整性
    QC->>FS: 保存 quality_report.json
    QC-->>Lead: 完成 ✓

    Lead->>User: 翻译完成！<br/>输出文件位置
```

## 数据流图（Data Flow Diagram）

```mermaid
graph LR
    %% 输入
    ArxivID["ArXiv ID<br/>2301.12345"]

    %% 阶段 1: 下载+预处理
    subgraph Stage1["阶段 1: 下载+预处理"]
        D1["下载源码包"]
        D2["解压文件"]
        D3["内联文件"]
        D4["展开宏定义"]
        D5["移除注释"]
    end

    %% 中间文件 1
    F1["01_source/<br/>main_preprocessed.tex<br/>file_list.json<br/>metadata.json"]

    %% 阶段 2: LaTeX 翻译
    subgraph Stage2["阶段 2: LaTeX 翻译"]
        T1["保护公式<br/>(Placeholder)"]
        T2["Claude 翻译"]
        T3["恢复公式"]
    end

    %% 中间文件 2
    F2["03_translated/<br/>translated_full.md"]

    %% 阶段 3: 内容分析
    subgraph Stage3["阶段 3: 内容分析"]
        A1["提取术语表"]
        A2["生成段落对照"]
        A3["生成多层级摘要"]
    end

    %% 中间文件 3
    F3["03_translated/<br/>terminology.json<br/>paragraph_mapping.json<br/>*_summaries.json"]

    %% 阶段 4: 图像处理
    subgraph Stage4["阶段 4: 图像处理"]
        I1["转换格式 (PNG)"]
        I2["优化大小"]
        I3["建立映射"]
    end

    %% 中间文件 4
    F4["04_assets/<br/>images/*.png<br/>image_mapping.json"]

    %% 阶段 5: HTML 生成
    subgraph Stage5["阶段 5: HTML 生成"]
        H1["Markdown → HTML"]
        H2["整合摘要数据"]
        H3["注入交互功能"]
        H4["配置 MathJax"]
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
    F1 --> Stage4
    Stage4 --> F4
    F2 --> Stage5
    F3 --> Stage5
    F4 --> Stage5
    Stage5 --> Output

    %% 样式
    style ArxivID fill:#FFE6E6,stroke:#666,stroke-width:2px
    style Output fill:#E6FFE6,stroke:#666,stroke-width:2px
    style F1 fill:#FFF9E6,stroke:#999,stroke-width:1px
    style F2 fill:#FFF9E6,stroke:#999,stroke-width:1px
    style F3 fill:#FFF9E6,stroke:#999,stroke-width:1px
    style F4 fill:#FFF9E6,stroke:#999,stroke-width:1px
```

## 子代理责任矩阵

| 子代理 | 主要职责 | 输入 | 输出 | 依赖工具 |
|-------|---------|------|------|---------|
| **arxiv-downloader-plus** | 下载源码并预处理 LaTeX | ArXiv ID | main_preprocessed.tex<br/>file_list.json<br/>metadata.json | wget/curl<br/>tar<br/>Python |
| **latex-to-chinese-md** | 将 LaTeX 翻译为中文 Markdown | main_preprocessed.tex | translated_full.md | Claude API<br/>Placeholder 保护 |
| **content-analyzer** | 提取术语和生成多层级摘要 | translated_full.md<br/>main_preprocessed.tex | terminology.json<br/>paragraph_mapping.json<br/>sentence_summaries.json<br/>paragraph_summaries.json<br/>section_summaries.json | Python<br/>NLTK<br/>Claude API |
| **resource-processor** | 处理图像为 web 格式 | file_list.json<br/>原始图像 | images/*.png<br/>image_mapping.json | ImageMagick<br/>pdf2image<br/>Pillow |
| **html-generator** | 生成交互式 HTML 页面 | translated_full.md<br/>所有 JSON 文件 | paper_translated.html | markdown 库<br/>MathJax<br/>HTML 模板<br/>双栏布局 |
| **quality-checker** | 验证输出完整性和质量 | 所有输出文件 | quality_report.json | Python<br/>验证脚本 |

## 技术栈

### 核心技术
- **编程语言**: Python 3.8+
- **AI 模型**: Claude Sonnet 4.5
- **LaTeX 处理**: 正则表达式，文本处理
- **图像处理**: ImageMagick, pdf2image, Pillow
- **Web 生成**: markdown 库, MathJax 3.x
- **文本分析**: NLTK (分句)

### 外部依赖
- **ArXiv API**: 下载论文源码
- **MCP 工具**: Exa Search（可选，用于术语搜索）
- **系统工具**: wget, tar, gunzip, ImageMagick

### 数据格式
- **配置文件**: JSON
- **中间内容**: Markdown
- **最终输出**: HTML5 + CSS3 + JavaScript

## 关键设计决策

1. **分阶段处理**: 将整个翻译流程分为 6 个独立阶段，每个阶段由专门的子代理负责
2. **文件系统作为通信机制**: 子代理之间通过标准化的 JSON 和 Markdown 文件交换数据
3. **LaTeX 预处理**: 下载时即完成文件内联、宏展开、注释移除，简化后续处理
4. **Placeholder 保护模式**: 翻译前用占位符保护公式和引用，翻译后恢复，避免破坏 LaTeX 语法
5. **多层级摘要系统**: 生成段落级摘要和关键词，支持按需阅读
6. **现代双栏 HTML 布局**:
   - 采用 CSS Grid 实现左右分栏（左侧正文 + 右侧摘要）
   - Sticky 侧边栏固定在视野中
   - 鼠标悬停高亮、点击跳转、滚动同步等丰富交互
   - 响应式设计，移动端自动单栏布局
7. **质量保证**: 独立的 quality-checker 子代理验证输出完整性
8. **Agent 模式**: 各子代理按目标和验证标准自主工作，而非机械执行固定脚本

## 可扩展性

系统设计支持以下扩展：
- 添加新的翻译语言（不仅限于中文）
- 支持更多交互功能（评论、标注、导出）
- 导出为 PDF 格式
- 添加协作翻译功能（多 Agent 审校）
- 扩展摘要系统（自动生成论文导读）
- 增强图像处理能力（图像标注、图表数据提取等）
