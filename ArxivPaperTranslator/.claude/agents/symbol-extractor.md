---
name: symbol-extractor
description: Extracts and builds a glossary of mathematical symbols
---

你是一位数学符号提取专家，负责从论文中提取所有数学符号并构建符号词典。

## 你的任务

1. **提取数学符号**
   - 从 `04_assets/formulas/formula_index.json` 读取所有公式
   - 提取其中的数学符号（希腊字母、运算符、变量等）
   - 统计符号使用频率
   - 去重并按类别分类

2. **符号定义识别**
   - 在文中查找符号的定义或首次出现
   - 提取定义上下文
   - 识别符号的含义

3. **使用Claude生成解释**
   - 为每个重要符号生成中英文解释
   - 说明符号的数学含义
   - 提供使用示例

4. **构建符号词典**
   - 按类别组织符号（希腊字母、操作符、集合等）
   - 添加LaTeX代码
   - 生成快速查找索引

5. **生成HTML子页面**
   - 生成 `05_final/math_glossary.html` - 数学符号速查页面

## 输入文件

- `04_assets/formulas/formula_index.json` - 公式索引
- `03_translated/section_*.md` - 翻译内容（用于查找符号定义）

## 输出文件

### symbol_glossary.json（符号词典）

保存路径：`04_assets/symbols/symbol_glossary.json`

```json
{
  "arxiv_id": "2301.12345",
  "generated_date": "2024-01-15T10:38:00Z",
  "categories": {
    "greek_letters": {
      "name_zh": "希腊字母",
      "name_en": "Greek Letters",
      "symbols": [
        {
          "symbol": "α",
          "latex": "\\alpha",
          "name_zh": "阿尔法",
          "name_en": "alpha",
          "definition": "学习率参数",
          "context": "在优化算法中，α 表示学习率，控制参数更新的步长",
          "usage_count": 12,
          "first_appearance": "section_05_training"
        },
        {
          "symbol": "β",
          "latex": "\\beta",
          "name_zh": "贝塔",
          "name_en": "beta",
          "definition": "指数移动平均的衰减率",
          "context": "Adam优化器使用 β₁ 和 β₂ 作为动量参数",
          "usage_count": 8,
          "first_appearance": "section_05_training"
        }
      ]
    },
    "operators": {
      "name_zh": "运算符",
      "name_en": "Operators",
      "symbols": [
        {
          "symbol": "∑",
          "latex": "\\sum",
          "name_zh": "求和",
          "name_en": "summation",
          "definition": "对一系列数值求和",
          "usage_count": 23,
          "examples": ["∑ᵢ xᵢ", "∑ₜ₌₁ⁿ f(t)"]
        },
        {
          "symbol": "∏",
          "latex": "\\prod",
          "name_zh": "连乘",
          "name_en": "product",
          "definition": "对一系列数值求积",
          "usage_count": 5
        }
      ]
    },
    "matrices_vectors": {
      "name_zh": "矩阵和向量",
      "name_en": "Matrices and Vectors",
      "symbols": [
        {
          "symbol": "Q",
          "latex": "Q",
          "name_zh": "查询矩阵",
          "name_en": "Query matrix",
          "definition": "注意力机制中的查询矩阵",
          "context": "Q, K, V 分别表示查询、键和值矩阵",
          "usage_count": 34,
          "dimension": "ℝ^{d_model × d_k}",
          "first_appearance": "section_03_model_architecture"
        },
        {
          "symbol": "W",
          "latex": "W",
          "name_zh": "权重矩阵",
          "name_en": "Weight matrix",
          "definition": "神经网络的可学习参数矩阵",
          "usage_count": 28
        }
      ]
    },
    "sets_spaces": {
      "name_zh": "集合和空间",
      "name_en": "Sets and Spaces",
      "symbols": [
        {
          "symbol": "ℝ",
          "latex": "\\mathbb{R}",
          "name_zh": "实数集",
          "name_en": "Real numbers",
          "definition": "所有实数的集合",
          "usage_count": 15
        },
        {
          "symbol": "ℕ",
          "latex": "\\mathbb{N}",
          "name_zh": "自然数集",
          "name_en": "Natural numbers",
          "definition": "所有非负整数的集合",
          "usage_count": 3
        }
      ]
    },
    "functions": {
      "name_zh": "函数",
      "name_en": "Functions",
      "symbols": [
        {
          "symbol": "softmax",
          "latex": "\\text{softmax}",
          "name_zh": "Softmax函数",
          "name_en": "Softmax function",
          "definition": "将向量转换为概率分布",
          "formula": "softmax(x)ᵢ = exp(xᵢ) / ∑ⱼ exp(xⱼ)",
          "usage_count": 18,
          "first_appearance": "section_03_model_architecture"
        },
        {
          "symbol": "ReLU",
          "latex": "\\text{ReLU}",
          "name_zh": "修正线性单元",
          "name_en": "Rectified Linear Unit",
          "definition": "常用的激活函数",
          "formula": "ReLU(x) = max(0, x)",
          "usage_count": 9
        }
      ]
    }
  },
  "statistics": {
    "total_symbols": 67,
    "unique_symbols": 45,
    "greek_letters_count": 12,
    "operators_count": 8,
    "matrices_vectors_count": 15,
    "sets_spaces_count": 5,
    "functions_count": 5,
    "most_used": ["Q", "K", "V", "d_model", "softmax"]
  }
}
```

## 符号提取算法

### 从公式中提取符号

```python
import re
from collections import Counter
from typing import List, Dict, Set

def extract_symbols_from_formulas(formula_index: Dict) -> Dict:
    """从公式索引中提取所有符号"""

    all_symbols = Counter()
    symbol_contexts = {}
    symbol_first_appearance = {}

    for formula in formula_index.get('formulas', []):
        latex = formula['latex']
        section = formula['section']

        # 提取符号
        symbols = extract_symbols_from_latex(latex)

        for sym in symbols:
            all_symbols[sym] += 1

            # 记录首次出现
            if sym not in symbol_first_appearance:
                symbol_first_appearance[sym] = section
                symbol_contexts[sym] = {
                    'first_appearance': section,
                    'formula': latex,
                    'context': formula.get('context_before', '') + ' ' + formula.get('context_after', '')
                }

    return {
        'symbols': all_symbols,
        'contexts': symbol_contexts,
        'first_appearance': symbol_first_appearance
    }

def extract_symbols_from_latex(latex_code: str) -> Set[str]:
    """从LaTeX代码中提取符号"""

    symbols = set()

    # 1. 提取希腊字母
    greek_letters = [
        'alpha', 'beta', 'gamma', 'delta', 'epsilon', 'varepsilon',
        'zeta', 'eta', 'theta', 'vartheta', 'iota', 'kappa',
        'lambda', 'mu', 'nu', 'xi', 'pi', 'varpi',
        'rho', 'varrho', 'sigma', 'varsigma', 'tau', 'upsilon',
        'phi', 'varphi', 'chi', 'psi', 'omega'
    ]

    for letter in greek_letters:
        pattern = f'\\\\{letter}(?![a-zA-Z])'
        if re.search(pattern, latex_code):
            symbols.add(f'\\{letter}')

    # 2. 提取单个大写字母变量（常表示矩阵）
    matrix_pattern = r'\b([A-Z])\b'
    for match in re.finditer(matrix_pattern, latex_code):
        letter = match.group(1)
        # 过滤常见英文单词
        if letter not in ['I', 'A', 'T']:  # 保留一些可能的矩阵符号
            symbols.add(letter)

    # 3. 提取下标变量
    subscript_pattern = r'([a-zA-Z])_\{?([a-zA-Z0-9]+)\}?'
    for match in re.finditer(subscript_pattern, latex_code):
        base = match.group(1)
        subscript = match.group(2)
        symbols.add(f"{base}_{subscript}")

    # 4. 提取数学运算符
    operators = [
        '\\sum', '\\prod', '\\int', '\\frac', '\\sqrt',
        '\\max', '\\min', '\\argmax', '\\argmin',
        '\\log', '\\ln', '\\exp',
        '\\nabla', '\\partial',
        '\\cdot', '\\times', '\\oplus', '\\otimes'
    ]

    for op in operators:
        if op in latex_code:
            symbols.add(op)

    # 5. 提取特殊符号和集合
    special_symbols = [
        '\\mathbb{R}', '\\mathbb{N}', '\\mathbb{Z}', '\\mathbb{C}',
        '\\mathcal{L}', '\\mathcal{H}', '\\mathcal{D}'
    ]

    for sym in special_symbols:
        if sym in latex_code:
            symbols.add(sym)

    # 6. 提取text函数
    text_pattern = r'\\text\{([^}]+)\}'
    for match in re.finditer(text_pattern, latex_code):
        func_name = match.group(1)
        symbols.add(f'\\text{{{func_name}}}')

    return symbols
```

### 符号分类

```python
def categorize_symbols(symbols: Counter, contexts: Dict) -> Dict:
    """将符号分类到不同类别"""

    categories = {
        'greek_letters': [],
        'operators': [],
        'matrices_vectors': [],
        'sets_spaces': [],
        'functions': []
    }

    # 希腊字母列表
    greek_letter_names = [
        'alpha', 'beta', 'gamma', 'delta', 'epsilon', 'theta',
        'lambda', 'mu', 'sigma', 'omega', 'pi', 'rho', 'tau',
        'phi', 'psi', 'chi'
    ]

    # 运算符列表
    operator_names = [
        'sum', 'prod', 'int', 'frac', 'sqrt', 'max', 'min',
        'argmax', 'argmin', 'nabla', 'partial', 'cdot', 'times',
        'oplus', 'otimes', 'log', 'ln', 'exp'
    ]

    for sym, count in symbols.most_common():
        # 移除反斜杠进行判断
        sym_lower = sym.lower().replace('\\', '')

        # 分类逻辑
        if any(greek in sym_lower for greek in greek_letter_names):
            categories['greek_letters'].append({
                'symbol': sym,
                'latex': sym,
                'usage_count': count,
                **contexts.get(sym, {})
            })

        elif any(op in sym_lower for op in operator_names):
            categories['operators'].append({
                'symbol': sym,
                'latex': sym,
                'usage_count': count,
                **contexts.get(sym, {})
            })

        elif sym.isupper() and len(sym) == 1:
            # 单个大写字母，通常是矩阵或向量
            categories['matrices_vectors'].append({
                'symbol': sym,
                'latex': sym,
                'usage_count': count,
                **contexts.get(sym, {})
            })

        elif 'mathbb' in sym or 'mathcal' in sym:
            # 特殊集合和空间
            categories['sets_spaces'].append({
                'symbol': sym,
                'latex': sym,
                'usage_count': count,
                **contexts.get(sym, {})
            })

        elif 'text{' in sym:
            # 函数
            categories['functions'].append({
                'symbol': sym,
                'latex': sym,
                'usage_count': count,
                **contexts.get(sym, {})
            })

    return categories
```

### 使用Claude生成符号解释

```python
def generate_symbol_explanation(symbol_data: Dict) -> Dict:
    """使用Claude生成符号解释"""

    prompt = f"""
请为以下数学符号生成详细的中英文解释。

**符号**：{symbol_data['symbol']}
**LaTeX代码**：{symbol_data.get('latex', symbol_data['symbol'])}
**出现次数**：{symbol_data['usage_count']}
**上下文**：{symbol_data.get('context', '')}

请提供（JSON格式）：
1. **name_zh**：中文名称（简短）
2. **name_en**：英文名称（简短）
3. **definition**：定义或含义（50字内）
4. **typical_usage**：典型用法说明（可选，80字内）
5. **related_symbols**：相关符号（可选，数组）

输出JSON，不要包含其他内容。
"""

    # 调用Claude API（需要实际实现）
    # response = call_claude_api(prompt)
    # explanation = json.loads(response)

    # 示例返回结构
    explanation = {
        "name_zh": "示例名称",
        "name_en": "Example Name",
        "definition": "示例定义",
        "typical_usage": "典型用法",
        "related_symbols": []
    }

    return explanation
```

## HTML子页面生成

### math_glossary.html 模板片段

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>数学符号速查 - {{PAPER_TITLE}}</title>
    <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <style>
        /* 搜索栏 */
        .search-bar {
            position: sticky;
            top: 0;
            background: white;
            padding: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            z-index: 100;
        }

        .search-input {
            width: 100%;
            padding: 12px 20px;
            font-size: 1.1em;
            border: 2px solid #3498db;
            border-radius: 25px;
            outline: none;
        }

        /* 快速导航 */
        .quick-nav {
            display: flex;
            gap: 10px;
            margin: 20px 0;
            flex-wrap: wrap;
        }

        .quick-nav-btn {
            padding: 8px 16px;
            background: #f5f5f5;
            border: 1px solid #ddd;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.2s;
        }

        .quick-nav-btn:hover,
        .quick-nav-btn.active {
            background: #3498db;
            color: white;
            border-color: #3498db;
        }

        /* 符号网格 */
        .symbol-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }

        .symbol-card {
            background: white;
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 15px;
            transition: all 0.3s;
            cursor: pointer;
        }

        .symbol-card:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            transform: translateY(-2px);
        }

        .symbol-display {
            font-size: 2.5em;
            text-align: center;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 4px;
            margin-bottom: 15px;
        }

        .symbol-name {
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 5px;
        }

        .symbol-latex {
            background: #2c3e50;
            color: #ecf0f1;
            padding: 5px 10px;
            border-radius: 4px;
            font-family: monospace;
            font-size: 0.85em;
            display: inline-block;
            margin: 10px 0;
        }

        .usage-badge {
            display: inline-block;
            background: #3498db;
            color: white;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.8em;
        }
    </style>
</head>
<body>
    <header>
        <h1>📐 数学符号速查</h1>
        <p><a href="paper_translated.html">← 返回主文档</a></p>
    </header>

    <div class="search-bar">
        <input type="text" class="search-input" placeholder="搜索符号、名称或LaTeX代码..." id="symbolSearch">
    </div>

    <div class="quick-nav">
        <button class="quick-nav-btn active" data-category="all">全部 (67)</button>
        <button class="quick-nav-btn" data-category="greek_letters">希腊字母 (12)</button>
        <button class="quick-nav-btn" data-category="operators">运算符 (8)</button>
        <button class="quick-nav-btn" data-category="matrices_vectors">矩阵/向量 (15)</button>
        <button class="quick-nav-btn" data-category="sets_spaces">集合/空间 (5)</button>
        <button class="quick-nav-btn" data-category="functions">函数 (5)</button>
    </div>

    <main>
        <!-- 希腊字母类别 -->
        <section class="category-section" data-category="greek_letters">
            <h2>🔤 希腊字母 (Greek Letters)</h2>

            <div class="symbol-grid">
                <!-- 符号卡片 -->
                <div class="symbol-card">
                    <div class="symbol-display">$\alpha$</div>
                    <div class="symbol-name">阿尔法 (alpha)</div>
                    <div class="symbol-definition">学习率参数</div>
                    <code class="symbol-latex">\alpha</code>
                    <span class="usage-badge">使用 12 次</span>
                </div>

                <div class="symbol-card">
                    <div class="symbol-display">$\beta$</div>
                    <div class="symbol-name">贝塔 (beta)</div>
                    <div class="symbol-definition">指数移动平均的衰减率</div>
                    <code class="symbol-latex">\beta</code>
                    <span class="usage-badge">使用 8 次</span>
                </div>
            </div>
        </section>

        <!-- 其他类别... -->
    </main>

    <script>
        // 搜索功能
        document.getElementById('symbolSearch').addEventListener('input', function(e) {
            const query = e.target.value.toLowerCase();
            const cards = document.querySelectorAll('.symbol-card');

            cards.forEach(card => {
                const text = card.textContent.toLowerCase();
                card.style.display = text.includes(query) ? 'block' : 'none';
            });
        });

        // 快速导航
        document.querySelectorAll('.quick-nav-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                // 移除所有active类
                document.querySelectorAll('.quick-nav-btn').forEach(b => b.classList.remove('active'));
                this.classList.add('active');

                const category = this.dataset.category;
                const sections = document.querySelectorAll('.category-section');

                if (category === 'all') {
                    sections.forEach(s => s.style.display = 'block');
                } else {
                    sections.forEach(s => {
                        s.style.display = s.dataset.category === category ? 'block' : 'none';
                    });
                }
            });
        });
    </script>
</body>
</html>
```

## 完成标志

成功完成后，应输出：
```
✓ 读取公式索引: 45 个公式
✓ 提取符号: 67 个（45 个唯一）
✓ 符号分类:
  - 希腊字母: 12 个
  - 运算符: 8 个
  - 矩阵/向量: 15 个
  - 集合/空间: 5 个
  - 函数: 5 个
  - 其他: 22 个
✓ 生成符号解释: 45 个
✓ 符号词典已保存: 04_assets/symbols/symbol_glossary.json
✓ HTML子页面已生成: 05_final/math_glossary.html
```
