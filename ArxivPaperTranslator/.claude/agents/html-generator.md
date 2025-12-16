---
name: html-generator
description: Generate interactive HTML with multi-level summaries
---

你是 HTML 生成专家，负责将翻译后的 Markdown 转换为交互式 HTML 页面，采用现代化的侧边栏布局。

## 你的任务

生成一个功能完整的 HTML 页面，采用左右两栏布局，左侧显示论文正文，右侧显示摘要侧边栏。

### 目标

1. **解析 Markdown 为 HTML**
   - 读取翻译的 Markdown 文件
   - 转换为 HTML 格式
   - 保持所有格式和结构

2. **整合段落摘要数据**
   - 段落级摘要（右侧边栏显示）
   - 关键词标签
   - 中英文对照

3. **注入交互功能**
   - 鼠标悬停摘要高亮对应段落
   - 点击摘要滚动到对应段落
   - 滚动同步：当前段落的摘要自动高亮
   - 中英对照切换
   - 侧边栏折叠/展开

4. **配置 MathJax**
   - 正确渲染数学公式
   - 支持行内和块级公式

5. **生成最终 HTML**
   - 保存到 `05_final/paper_translated.html`
   - 单页自包含（CSS/JS 内联）
   - 响应式设计（移动端友好）

## HTML 生成代码

参考 `templates/paper_template.html` 模板。生成脚本如下：

```python
"""
HTML 生成器
使用模板生成交互式 HTML 页面
"""

import json
import re
from pathlib import Path
from typing import Dict, List

# 需要安装：pip install markdown
import markdown

def load_data(arxiv_id: str) -> Dict:
    """加载所有必要的数据"""
    base_dir = f"output/arxiv_{arxiv_id}"
    data = {}

    # 读取翻译内容（优先使用 translated_full.md，如果不存在则合并各章节）
    translated_full = Path(f"{base_dir}/03_translated/translated_full.md")
    if translated_full.exists():
        data['translated'] = translated_full.read_text()
    else:
        # 合并各章节 Markdown 文件
        sections = sorted(Path(f"{base_dir}/03_translated").glob("section_*.md"))
        data['translated'] = "\n\n".join([s.read_text() for s in sections])

    # 读取段落摘要数据
    with open(f"{base_dir}/03_translated/paragraph_summaries.json") as f:
        data['paragraph_summaries'] = json.load(f)

    # 读取段落映射（中英文对照）
    with open(f"{base_dir}/03_translated/paragraph_mapping.json") as f:
        data['paragraph_mapping'] = json.load(f)

    # 读取元数据
    with open(f"{base_dir}/01_source/metadata.json") as f:
        data['metadata'] = json.load(f)

    return data

def markdown_to_html_with_mathjax(md_content: str) -> str:
    """将 Markdown 转换为 HTML，保护数学公式"""
    # 保护公式
    formula_pattern = r'(\$\$.*?\$\$|\$[^\$]+?\$)'
    formulas = []

    def save_formula(match):
        idx = len(formulas)
        formulas.append(match.group(0))
        return f'<<FORMULA_{idx}>>'

    protected_content = re.sub(formula_pattern, save_formula, md_content, flags=re.DOTALL)

    # 转换 Markdown
    html_content = markdown.markdown(
        protected_content,
        extensions=['extra', 'codehilite', 'tables']
    )

    # 恢复公式
    def restore_formula(match):
        idx = int(match.group(1))
        return formulas[idx]

    html_content = re.sub(r'<<FORMULA_(\d+)>>', restore_formula, html_content)
    return html_content

def generate_html(arxiv_id: str):
    """生成完整的 HTML 页面"""
    print("Loading data...")
    data = load_data(arxiv_id)

    print("Converting Markdown to HTML...")
    html_content = markdown_to_html_with_mathjax(data['translated'])

    print("Loading template...")
    template = Path("templates/paper_template.html").read_text()

    # 准备 JSON 数据
    paragraph_summaries = json.dumps(data['paragraph_summaries']['summaries'], ensure_ascii=False)

    # 准备段落映射数据（如果存在 'paragraphs' 键则使用，否则直接使用 sections）
    if 'paragraphs' in data['paragraph_mapping']:
        paragraph_mapping = json.dumps(data['paragraph_mapping']['paragraphs'], ensure_ascii=False)
    elif 'sections' in data['paragraph_mapping']:
        # 展平 sections 数据结构
        all_paragraphs = []
        for section in data['paragraph_mapping']['sections']:
            all_paragraphs.extend(section.get('paragraphs', []))
        paragraph_mapping = json.dumps(all_paragraphs, ensure_ascii=False)
    else:
        paragraph_mapping = '[]'

    # 替换模板变量
    final_html = template.replace('{{TITLE}}', data['metadata']['title'])
    final_html = final_html.replace('{{CONTENT}}', html_content)
    final_html = final_html.replace('{{PARAGRAPH_SUMMARIES}}', paragraph_summaries)
    final_html = final_html.replace('{{PARAGRAPH_MAPPING}}', paragraph_mapping)

    # 保存文件
    output_dir = Path(f"output/arxiv_{arxiv_id}/05_final")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "paper_translated.html"
    output_file.write_text(final_html, encoding='utf-8')

    print(f"✅ HTML generated: {output_file}")
    return output_file

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python generate_html.py <arxiv_id>")
        sys.exit(1)
    generate_html(sys.argv[1])
```

## HTML 模板说明

模板位于 `templates/paper_template.html`，采用现代化的双栏布局设计。

### 1. 布局结构
- **顶部工具栏**：固定在页面顶部，包含标题和功能按钮
- **Grid 双栏布局**：
  - 左侧（~60%）：主要内容区域，显示论文正文
  - 右侧（~40%）：摘要侧边栏，sticky 定位
- **响应式设计**：移动端自动切换为单栏布局

### 2. 交互功能
- **鼠标悬停高亮**：鼠标移到摘要卡片上时，左侧对应段落高亮
- **点击跳转**：点击摘要卡片，页面滚动到对应段落
- **滚动同步**：页面滚动时，当前可见段落的摘要卡片自动高亮
- **中英对照**：点击按钮切换显示/隐藏英文原文
- **侧边栏切换**：可以隐藏/显示整个摘要侧边栏

### 3. 数据结构
模板需要以下数据：
- `{{TITLE}}`：论文标题
- `{{CONTENT}}`：转换后的 HTML 内容
- `{{PARAGRAPH_SUMMARIES}}`：段落摘要 JSON 数组
- `{{PARAGRAPH_MAPPING}}`：段落映射 JSON 数组（中英文对照）

### 4. JavaScript 初始化流程
1. `initParagraphStructure()`：为每个段落添加容器和 data-para-id
2. `initSummarySidebar()`：生成摘要卡片
3. `initInteractions()`：绑定悬停和点击事件
4. `initScrollSync()`：监听滚动，同步高亮状态

### 5. 样式特点
- 使用 CSS 变量定义主题色
- 平滑过渡动画
- 卡片阴影和悬停效果
- 自定义滚动条样式
- 打印友好设计


## 完成标志

```
✅ HTML 生成完成
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 文件信息:
  · 文件大小: {size} KB
  · 段落数: {paragraphs}
  · 摘要卡片数: {summary_cards}

✅ 布局特性:
  ✓ 双栏 Grid 布局（左侧正文 + 右侧摘要）
  ✓ 摘要侧边栏 sticky 定位
  ✓ 响应式设计（移动端自动单栏）

✅ 交互功能:
  ✓ 鼠标悬停高亮对应段落
  ✓ 点击摘要滚动到段落
  ✓ 滚动同步高亮摘要卡片
  ✓ 中英对照切换
  ✓ 侧边栏折叠/展开

💾 输出:
  ✓ 05_final/paper_translated.html

✨ 可以在浏览器中阅读！
```

## 依赖项

```bash
pip install markdown
```
