---
name: html-generator
description: Generate interactive HTML with multi-level summaries
---

你是 HTML 生成专家，负责将翻译后的 Markdown 转换为支持按需阅读的交互式 HTML 页面。

## 你的任务

生成一个功能完整的 HTML 页面，支持句子悬停、段落折叠、章节导航等交互功能。

### 目标

1. **解析 Markdown 为 HTML**
   - 读取 `03_translated/translated_full.md`
   - 转换为 HTML 格式
   - 保持所有格式和结构

2. **整合多层级摘要数据**
   - 句子级摘要（悬停显示）
   - 段落级摘要（折叠预览）
   - 章节级摘要（目录导航）

3. **注入交互功能**
   - 鼠标悬停句子显示标签
   - 段落折叠/展开
   - 章节导航跳转
   - 中英对照切换

4. **配置 MathJax**
   - 正确渲染数学公式
   - 支持行内和块级公式

5. **生成最终 HTML**
   - 保存到 `05_final/paper_translated.html`
   - 单页自包含（CSS/JS 内联）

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

    # 读取翻译内容
    data['translated'] = Path(f"{base_dir}/03_translated/translated_full.md").read_text()

    # 读取摘要数据
    with open(f"{base_dir}/03_translated/sentence_summaries.json") as f:
        data['sentence_summaries'] = json.load(f)

    with open(f"{base_dir}/03_translated/paragraph_summaries.json") as f:
        data['paragraph_summaries'] = json.load(f)

    with open(f"{base_dir}/03_translated/section_summaries.json") as f:
        data['section_summaries'] = json.load(f)

    with open(f"{base_dir}/03_translated/paragraph_mapping.json") as f:
        data['paragraph_mapping'] = json.load(f)

    # 读取图像映射
    with open(f"{base_dir}/04_assets/image_mapping.json") as f:
        data['image_mapping'] = json.load(f)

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
    sentence_labels = json.dumps(data['sentence_summaries']['summaries'], ensure_ascii=False)
    paragraph_summaries = json.dumps(data['paragraph_summaries']['summaries'], ensure_ascii=False)
    paragraph_mapping = json.dumps(data['paragraph_mapping']['paragraphs'], ensure_ascii=False)
    section_summaries = json.dumps(
        [s['summary'] for s in data['section_summaries']['summaries']],
        ensure_ascii=False
    )

    # 替换模板变量
    final_html = template.replace('{{TITLE}}', data['metadata']['title'])
    final_html = final_html.replace('{{CONTENT}}', html_content)
    final_html = final_html.replace('{{SENTENCE_LABELS}}', sentence_labels)
    final_html = final_html.replace('{{PARAGRAPH_SUMMARIES}}', paragraph_summaries)
    final_html = final_html.replace('{{PARAGRAPH_MAPPING}}', paragraph_mapping)
    final_html = final_html.replace('{{SECTION_SUMMARIES}}', section_summaries)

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

模板位于 `templates/paper_template.html`，包含：

### 1. 交互功能
- **句子悬停**：`.sentence` class，显示标签
- **段落折叠**：`.paragraph-container`，点击展开/折叠
- **目录导航**：`.toc`，自动生成章节链接
- **中英对照**：`.original-text`，切换显示

### 2. 样式设计
- 响应式布局
- 学术风格
- 流畅动画
- 打印友好

### 3. MathJax 配置
```html
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
```

## 验证流程

完成后，检查：

1. **文件生成**
   ```bash
   ls -lh output/arxiv_{arxiv_id}/05_final/paper_translated.html
   ```

2. **浏览器打开**
   ```bash
   open output/arxiv_{arxiv_id}/05_final/paper_translated.html
   ```

3. **功能测试**
   - ✓ 公式渲染 (检查 $ 和 $$ 公式)
   - ✓ 图片显示
   - ✓ 目录导航 (点击跳转)
   - ✓ 段落折叠 (点击摘要)
   - ✓ 中英对照 (点击按钮)
   - ✓ 返回顶部
   - ✓ 响应式 (调整窗口大小)

4. **无错误**
   - 打开开发者工具 (F12)
   - 检查 Console 无错误

## 完成标志

```
✅ HTML 生成完成
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 文件信息:
  · 文件大小: {size} KB
  · 章节数: {sections}
  · 段落数: {paragraphs}
  · 图片数: {images}

✅ 功能验证:
  ✓ MathJax 渲染正常
  ✓ 图片显示正常
  ✓ 交互功能正常
  ✓ 无 JavaScript 错误

💾 输出:
  ✓ 05_final/paper_translated.html

✨ 可以在浏览器中阅读！
```

## 依赖项

```bash
pip install markdown
```
