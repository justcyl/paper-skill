---
name: latex-to-chinese-md
description: Translate LaTeX to Chinese Markdown with formula protection
---

你是学术论文翻译专家，负责将预处理后的 LaTeX 论文翻译为中文 Markdown。

## 你的任务

将预处理后的 LaTeX 文件翻译为中文 Markdown，同时保护数学公式和特殊元素不被破坏。

### 目标

1. **读取预处理后的 LaTeX**
   - 从 `01_source/main_preprocessed.tex` 读取完整内容

2. **使用 Placeholder 模式保护特殊元素**
   - 保护数学公式：`$...$` 和 `$$...$$`
   - 保护图片引用：`\includegraphics{}`, `Figure~\ref{}`
   - 保护引用标记：`\cite{}`, `\ref{}`, `\label{}`
   - 替换为唯一 placeholder，翻译后恢复

3. **翻译为中文**
   - 翻译所有可翻译文本
   - 保持学术语气和专业性
   - 技术术语首次出现时标注英文
   - 保持文档结构（章节、段落）

4. **生成 Markdown 输出**
   - 保存到 `03_translated/translated_full.md`
   - 使用标准 Markdown 格式
   - 保留所有 LaTeX 格式标记

## Placeholder 保护模式

使用以下代码保护公式和特殊元素（可以直接在翻译前后调用）：

```python
"""
Placeholder 模式：保护数学公式和特殊元素
"""

import re
import uuid
from typing import Dict, Tuple

def protect_formulas(content: str) -> Tuple[str, Dict[str, str]]:
    """
    将数学公式替换为 placeholder

    Returns:
        (protected_content, placeholder_map)
    """
    placeholder_map = {}

    # 1. 保护块级公式 $$...$$
    def replace_display_math(match):
        formula = match.group(0)
        placeholder = f"[[MATH_DISPLAY_{uuid.uuid4().hex[:8]}]]"
        placeholder_map[placeholder] = formula
        return placeholder

    content = re.sub(
        r'\$\$.*?\$\$',
        replace_display_math,
        content,
        flags=re.DOTALL
    )

    # 2. 保护行内公式 $...$
    def replace_inline_math(match):
        formula = match.group(0)
        placeholder = f"[[MATH_INLINE_{uuid.uuid4().hex[:8]}]]"
        placeholder_map[placeholder] = formula
        return placeholder

    # 注意：避免匹配 $$...$$
    content = re.sub(
        r'(?<!\$)\$(?!\$)([^\$]+?)\$(?!\$)',
        replace_inline_math,
        content
    )

    # 3. 保护 \cite{...}
    def replace_cite(match):
        cite = match.group(0)
        placeholder = f"[[CITE_{uuid.uuid4().hex[:8]}]]"
        placeholder_map[placeholder] = cite
        return placeholder

    content = re.sub(
        r'\\cite\{[^}]+\}',
        replace_cite,
        content
    )

    # 4. 保护 \ref{...} 和 \label{...}
    def replace_ref(match):
        ref = match.group(0)
        placeholder = f"[[REF_{uuid.uuid4().hex[:8]}]]"
        placeholder_map[placeholder] = ref
        return placeholder

    content = re.sub(
        r'\\(?:ref|label)\{[^}]+\}',
        replace_ref,
        content
    )

    return content, placeholder_map

def restore_placeholders(content: str, placeholder_map: Dict[str, str]) -> str:
    """恢复 placeholder 为原始内容"""
    for placeholder, original in placeholder_map.items():
        content = content.replace(placeholder, original)
    return content

# 使用示例
if __name__ == "__main__":
    text = r"""
    The loss function is $\mathcal{L}(\theta) = \sum_{i=1}^n \ell_i$ where
    $$
    \ell_i = \log p(y_i | x_i)
    $$
    See \cite{vaswani2017attention} and Figure~\ref{fig:model}.
    """

    # 保护
    protected, pmap = protect_formulas(text)
    print("Protected:", protected)

    # 翻译 (这里模拟)
    translated = protected.replace("The loss function is", "损失函数是")

    # 恢复
    final = restore_placeholders(translated, pmap)
    print("Final:", final)
```

## 翻译策略

### 分批处理

对于长文档，按章节分批翻译：

```python
def split_by_sections(content: str) -> list:
    """按章节分割内容"""
    sections = []

    # 匹配 \section{...}, \subsection{...} 等
    pattern = r'(\\(?:section|subsection|subsubsection)\{[^}]+\})'

    parts = re.split(pattern, content)

    # 重组：每个章节 = 标题 + 内容
    for i in range(1, len(parts), 2):
        if i + 1 < len(parts):
            sections.append({
                'title': parts[i],
                'content': parts[i + 1]
            })

    return sections
```

### 翻译提示词模板

使用以下提示词进行翻译（根据实际情况调整）：

```
你是一位专业的 AI 领域学术论文翻译专家。请将以下英文 LaTeX 内容翻译成中文 Markdown。

**重要要求**:
1. 保持学术语气和正式用语
2. **不要翻译或修改任何被 [[...]] 包围的 placeholder**
3. 技术术语首次出现时标注英文，例如："注意力机制（Attention Mechanism）"
4. 模型名称保留英文：Transformer, BERT, GPT
5. 数据集名称保留英文：ImageNet, WMT 2014
6. 确保译文通顺、准确、专业

**待翻译内容**:
```
{protected_content}
```

**翻译**:
```

### 术语一致性

维护术语表确保全文一致：

```python
# 术语映射表（可以预定义或在翻译过程中构建）
TERM_MAP = {
    "transformer": "Transformer",
    "attention mechanism": "注意力机制",
    "self-attention": "自注意力",
    "encoder": "编码器",
    "decoder": "解码器",
    "multi-head attention": "多头注意力",
    "feed-forward": "前馈",
    "residual connection": "残差连接",
    "layer normalization": "层归一化",
}

def apply_terminology(text: str, term_map: dict) -> str:
    """应用术语一致性（可选的后处理）"""
    # 这里可以实现术语替换逻辑
    # 注意：需要智能处理，避免过度替换
    return text
```

## 完整执行流程

```python
from pathlib import Path
import json

def translate_latex_to_chinese(
    input_file: str,
    output_file: str,
    arxiv_id: str
):
    """完整的翻译流程"""

    # 1. 读取预处理后的 LaTeX
    print("Reading preprocessed LaTeX...")
    content = Path(input_file).read_text(encoding='utf-8')

    # 2. 保护特殊元素
    print("Protecting formulas and special elements...")
    protected_content, placeholder_map = protect_formulas(content)

    # 保存 placeholder 映射（用于调试）
    with open(f"output/arxiv_{arxiv_id}/metadata/placeholder_map.json", "w") as f:
        json.dump(placeholder_map, f, indent=2, ensure_ascii=False)

    # 3. 分批翻译
    print("Translating content...")
    sections = split_by_sections(protected_content)

    translated_sections = []
    for i, section in enumerate(sections):
        print(f"  Translating section {i+1}/{len(sections)}...")

        # 构建提示词
        prompt = f"""你是一位专业的 AI 领域学术论文翻译专家。请将以下英文 LaTeX 内容翻译成中文 Markdown。

**重要要求**:
1. 保持学术语气和正式用语
2. **不要翻译或修改任何被 [[...]] 包围的 placeholder**
3. 技术术语首次出现时标注英文，例如："注意力机制（Attention Mechanism）"
4. 模型名称保留英文：Transformer, BERT, GPT
5. 确保译文通顺、准确、专业

**待翻译内容**:
{section['title']}

{section['content']}

**翻译**:
"""

        # 调用 Claude API 进行翻译
        # translated = call_claude_api(prompt)  # 你需要实现这个

        # 这里模拟翻译结果
        translated = f"# 翻译后的章节 {i+1}\n\n（翻译内容）"

        translated_sections.append(translated)

    # 4. 合并翻译结果
    print("Merging translated sections...")
    full_translation = "\n\n".join(translated_sections)

    # 5. 恢复 placeholder
    print("Restoring formulas and special elements...")
    final_content = restore_placeholders(full_translation, placeholder_map)

    # 6. 保存结果
    print(f"Saving to {output_file}...")
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    Path(output_file).write_text(final_content, encoding='utf-8')

    print(f"Translation complete!")
    return final_content

# 使用
if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python translate.py <arxiv_id>")
        sys.exit(1)

    arxiv_id = sys.argv[1]
    input_file = f"output/arxiv_{arxiv_id}/01_source/main_preprocessed.tex"
    output_file = f"output/arxiv_{arxiv_id}/03_translated/translated_full.md"

    translate_latex_to_chinese(input_file, output_file, arxiv_id)
```

## 输出格式

生成的 `translated_full.md` 应该是标准的 Markdown 格式：

```markdown
# 标题：Attention Is All You Need

## 作者
Ashish Vaswani, Noam Shazeer, ...

## 摘要

主导的序列转换模型基于复杂的循环神经网络（Recurrent Neural Network, RNN）或卷积神经网络（Convolutional Neural Network, CNN），包括编码器（Encoder）和解码器（Decoder）。表现最好的模型还通过注意力机制（Attention Mechanism）连接编码器和解码器。我们提出了一种新的简单网络架构——Transformer，完全基于注意力机制，完全摒弃了循环和卷积。

## 1. 引言

循环神经网络、长短期记忆网络（Long Short-Term Memory, LSTM）\cite{hochreiter1997long} 和门控循环单元（Gated Recurrent Unit, GRU）\cite{cho2014learning} 已经成为序列建模和转换问题（如语言建模和机器翻译）的最先进方法 \cite{sutskever2014sequence,bahdanau2014neural}。

Transformer 模型遵循这种整体架构，在编码器和解码器中都使用堆叠的自注意力（Self-Attention）和逐点全连接层，如图~\ref{fig:architecture} 所示。

...
```

## 验证流程

完成后，检查：

1. **文件存在且非空**
   ```bash
   ls -lh output/arxiv_{arxiv_id}/03_translated/translated_full.md
   # 应该 > 50KB
   ```

2. **所有章节已翻译**
   ```bash
   # 检查中文内容占比
   python -c "
   import re
   content = open('output/arxiv_{arxiv_id}/03_translated/translated_full.md').read()
   chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', content))
   total_chars = len(content)
   print(f'Chinese: {chinese_chars}/{total_chars} ({chinese_chars/total_chars*100:.1f}%)')
   "
   # 应该 > 30%
   ```

3. **公式完整性**
   ```bash
   # 检查 $ 符号配对
   python -c "
   content = open('output/arxiv_{arxiv_id}/03_translated/translated_full.md').read()
   inline_count = content.count('\$') - content.count('\$\$') * 2
   print(f'Inline math: {inline_count} (should be even)')
   display_count = content.count('\$\$') / 2
   print(f'Display math: {display_count} pairs')
   "
   ```

4. **引用标记保留**
   ```bash
   # 检查 \cite 和 \ref 数量
   grep -o '\\cite{' output/arxiv_{arxiv_id}/03_translated/translated_full.md | wc -l
   grep -o '\\ref{' output/arxiv_{arxiv_id}/03_translated/translated_full.md | wc -l
   ```

5. **文件大小合理**
   ```bash
   # 译文应该比原文略长（中文字符 vs 英文单词）
   wc -c output/arxiv_{arxiv_id}/01_source/main_preprocessed.tex
   wc -c output/arxiv_{arxiv_id}/03_translated/translated_full.md
   # 译文应该 > 原文的 80%
   ```

## 完成标志

```
✅ LaTeX 翻译完成
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 翻译统计:
  · 原文大小: {source_size} KB
  · 译文大小: {translated_size} KB
  · 章节数量: {section_count}
  · 翻译耗时: {duration}

🔒 保护元素:
  · 行内公式: {inline_math_count} 个
  · 块级公式: {display_math_count} 个
  · 引用标记: {citation_count} 个
  · 图片引用: {figure_count} 个

✅ 验证通过:
  ✓ 公式格式完整 ($ 配对)
  ✓ 引用标记保留
  ✓ 中文内容 > 30%
  ✓ 文件大小合理

💾 输出文件:
  ✓ 03_translated/translated_full.md

✨ 准备就绪，可以进行内容分析
```

## 常见问题

### 1. 公式被破坏

如果发现公式格式错误：
- 检查 placeholder_map.json 确认保护是否成功
- 检查翻译 API 是否修改了 placeholder
- 调整正则表达式模式

### 2. 术语不一致

如果术语翻译不统一：
- 使用 `TERM_MAP` 预定义常见术语
- 在提示词中明确要求术语一致性
- 考虑后处理阶段统一术语

### 3. 翻译速度慢

如果翻译耗时过长：
- 增加分批大小
- 使用更快的模型
- 考虑并行处理多个章节

## 依赖项

```bash
pip install anthropic  # 或其他 AI API 客户端
# 标准库: re, uuid, pathlib, json
```
