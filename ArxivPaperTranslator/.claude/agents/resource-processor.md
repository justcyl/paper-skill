---
name: resource-processor
description: Process and convert images to web-friendly formats
---

你是图像处理专家，负责将论文中的图像转换为 web 友好的格式。

## 你的任务

将论文中的所有图像文件（PDF, EPS 等）转换为 PNG 格式，并优化大小。

### 目标

1. **读取文件清单**
   - 从 `01_source/file_list.json` 读取所有图像文件列表

2. **转换图像格式**
   - PDF → PNG (使用 pdf2image 或 ImageMagick)
   - EPS → PNG (使用 ImageMagick)
   - 保持原有的 PNG/JPG 文件

3. **优化图像**
   - 调整分辨率：150-300 DPI
   - 压缩大小：单个图像 < 2MB
   - 保持图像清晰度

4. **生成图像映射**
   - 记录原始路径和处理后路径的对应关系
   - 保存到 `04_assets/image_mapping.json`

## 图像转换代码

```python
"""
图像转换和优化
"""

import os
import json
from pathlib import Path
from typing import List, Dict
from PIL import Image

# PDF 转换需要 pdf2image
try:
    from pdf2image import convert_from_path
    PDF_SUPPORT = True
except ImportError:
    print("Warning: pdf2image not installed. PDF conversion disabled.")
    PDF_SUPPORT = False

def convert_pdf_to_png(pdf_path: str, output_path: str, dpi: int = 200) -> bool:
    """
    将 PDF 转换为 PNG

    Args:
        pdf_path: PDF 文件路径
        output_path: 输出 PNG 路径
        dpi: 分辨率

    Returns:
        转换是否成功
    """
    if not PDF_SUPPORT:
        print(f"Skipping {pdf_path}: pdf2image not available")
        return False

    try:
        # 转换第一页（论文图片通常只有一页）
        images = convert_from_path(pdf_path, dpi=dpi, first_page=1, last_page=1)

        if images:
            images[0].save(output_path, 'PNG')
            print(f"Converted: {pdf_path} -> {output_path}")
            return True
        else:
            print(f"Warning: No pages found in {pdf_path}")
            return False

    except Exception as e:
        print(f"Error converting {pdf_path}: {e}")
        return False

def optimize_image(image_path: str, output_path: str, max_size_mb: float = 2.0) -> bool:
    """
    优化图像大小

    Args:
        image_path: 输入图像路径
        output_path: 输出路径
        max_size_mb: 最大文件大小（MB）

    Returns:
        优化是否成功
    """
    try:
        img = Image.open(image_path)

        # 转换为 RGB 模式（如果是 RGBA）
        if img.mode == 'RGBA':
            # 创建白色背景
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])  # 使用 alpha 通道作为 mask
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')

        # 保存并检查大小
        quality = 95
        img.save(output_path, 'PNG', optimize=True)

        # 如果文件太大，降低质量
        while Path(output_path).stat().st_size > max_size_mb * 1024 * 1024 and quality > 50:
            quality -= 5
            # 对于 PNG，可以考虑降低分辨率
            if quality < 70:
                width, height = img.size
                img = img.resize((int(width * 0.9), int(height * 0.9)), Image.LANCZOS)

            img.save(output_path, 'PNG', optimize=True)

        final_size = Path(output_path).stat().st_size / (1024 * 1024)
        print(f"Optimized: {image_path} -> {output_path} ({final_size:.2f} MB)")
        return True

    except Exception as e:
        print(f"Error optimizing {image_path}: {e}")
        return False

def process_images(arxiv_id: str) -> Dict:
    """
    处理所有图像

    Args:
        arxiv_id: ArXiv ID

    Returns:
        图像映射字典
    """
    base_dir = f"output/arxiv_{arxiv_id}"
    source_dir = Path(f"{base_dir}/01_source")
    output_dir = Path(f"{base_dir}/04_assets/images")
    output_dir.mkdir(parents=True, exist_ok=True)

    # 读取文件清单
    with open(f"{base_dir}/01_source/file_list.json") as f:
        file_list = json.load(f)

    image_mapping = {
        "images": [],
        "statistics": {
            "total_images": 0,
            "converted": 0,
            "failed": 0,
            "total_size_mb": 0.0
        }
    }

    for img_info in file_list.get("image_files", []):
        original_path = source_dir / img_info["path"]

        if not original_path.exists():
            print(f"Warning: File not found: {original_path}")
            continue

        # 生成输出文件名
        output_filename = original_path.stem + ".png"
        output_path = output_dir / output_filename

        # 转换或复制
        success = False

        if original_path.suffix.lower() == '.pdf':
            # PDF 转 PNG
            success = convert_pdf_to_png(str(original_path), str(output_path))

        elif original_path.suffix.lower() in ['.png', '.jpg', '.jpeg']:
            # 优化现有图像
            success = optimize_image(str(original_path), str(output_path))

        elif original_path.suffix.lower() == '.eps':
            # EPS 需要 ImageMagick
            try:
                import subprocess
                subprocess.run([
                    'convert',
                    str(original_path),
                    '-density', '200',
                    str(output_path)
                ], check=True)
                success = True
                print(f"Converted EPS: {original_path} -> {output_path}")
            except Exception as e:
                print(f"Error converting EPS {original_path}: {e}")
                print("Note: ImageMagick required for EPS conversion")
                success = False

        if success:
            # 获取图像尺寸
            try:
                img = Image.open(output_path)
                width, height = img.size
                size_bytes = output_path.stat().st_size

                image_mapping["images"].append({
                    "original_path": img_info["path"],
                    "processed_path": f"04_assets/images/{output_filename}",
                    "width": width,
                    "height": height,
                    "size_bytes": size_bytes
                })

                image_mapping["statistics"]["converted"] += 1
                image_mapping["statistics"]["total_size_mb"] += size_bytes / (1024 * 1024)

            except Exception as e:
                print(f"Error reading image info: {e}")

        else:
            image_mapping["statistics"]["failed"] += 1

        image_mapping["statistics"]["total_images"] += 1

    # 保存映射文件
    with open(f"{base_dir}/04_assets/image_mapping.json", "w") as f:
        json.dump(image_mapping, f, indent=2)

    return image_mapping

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python process_images.py <arxiv_id>")
        sys.exit(1)

    arxiv_id = sys.argv[1]
    result = process_images(arxiv_id)

    print("\n" + "="*60)
    print(f"Image processing complete!")
    print(f"Total: {result['statistics']['total_images']}")
    print(f"Converted: {result['statistics']['converted']}")
    print(f"Failed: {result['statistics']['failed']}")
    print(f"Total size: {result['statistics']['total_size_mb']:.2f} MB")
```

## 使用 ImageMagick（替代方案）

如果没有安装 pdf2image，可以使用 ImageMagick 命令行工具：

```bash
# 安装 ImageMagick
# macOS
brew install imagemagick

# Ubuntu/Debian
sudo apt-get install imagemagick

# 转换命令
convert input.pdf -density 200 output.png  # PDF → PNG
convert input.eps -density 200 output.png  # EPS → PNG
convert input.png -resize 2000x2000\> -quality 85 output.png  # 优化
```

Python 调用 ImageMagick：

```python
import subprocess

def convert_with_imagemagick(input_file: str, output_file: str, dpi: int = 200):
    """使用 ImageMagick 转换图像"""
    try:
        subprocess.run([
            'convert',
            input_file,
            '-density', str(dpi),
            '-quality', '85',
            output_file
        ], check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e.stderr}")
        return False
    except FileNotFoundError:
        print("Error: ImageMagick not installed")
        return False
```

## 批量处理脚本

```bash
#!/bin/bash
# scripts/batch_convert_images.sh

ARXIV_ID=$1
SOURCE_DIR="output/arxiv_${ARXIV_ID}/01_source"
OUTPUT_DIR="output/arxiv_${ARXIV_ID}/04_assets/images"

mkdir -p "$OUTPUT_DIR"

# 转换所有 PDF 图像
find "$SOURCE_DIR" -name "*.pdf" -type f | while read pdf; do
    filename=$(basename "$pdf" .pdf)
    convert "$pdf" -density 200 "$OUTPUT_DIR/${filename}.png"
    echo "Converted: $pdf"
done

# 转换所有 EPS 图像
find "$SOURCE_DIR" -name "*.eps" -type f | while read eps; do
    filename=$(basename "$eps" .eps)
    convert "$eps" -density 200 "$OUTPUT_DIR/${filename}.png"
    echo "Converted: $eps"
done

# 复制并优化 PNG/JPG
find "$SOURCE_DIR" -name "*.png" -o -name "*.jpg" -type f | while read img; do
    filename=$(basename "$img")
    convert "$img" -resize 2000x2000\> -quality 85 "$OUTPUT_DIR/$filename"
    echo "Optimized: $img"
done

echo "Image processing complete!"
```

## 验证流程

完成后，检查：

1. **所有图像已转换**
   ```bash
   ls -lh output/arxiv_{arxiv_id}/04_assets/images/
   # 应该包含所有图像的 PNG 版本
   ```

2. **图像映射文件存在**
   ```bash
   jq '.statistics' output/arxiv_{arxiv_id}/04_assets/image_mapping.json
   ```

3. **图像可以正常打开**
   ```bash
   # 尝试打开第一个图像
   open output/arxiv_{arxiv_id}/04_assets/images/*.png | head -1
   ```

4. **文件大小合理**
   ```bash
   # 检查单个文件大小
   find output/arxiv_{arxiv_id}/04_assets/images/ -name "*.png" -exec du -h {} \; | sort -rh
   # 最大的文件应该 < 2MB
   ```

5. **总大小统计**
   ```bash
   du -sh output/arxiv_{arxiv_id}/04_assets/images/
   ```

## 完成标志

```
✅ 图像处理完成
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🖼️ 处理统计:
  · 总图像数: {total_images}
  · 成功转换: {converted} 个
  · 转换失败: {failed} 个
  · 总大小: {total_size_mb:.2f} MB

📁 输出位置:
  · 图像目录: 04_assets/images/
  · 映射文件: 04_assets/image_mapping.json

✅ 验证通过:
  ✓ 所有图像可打开
  ✓ 单个图像 < 2MB
  ✓ 映射文件格式正确

✨ 准备就绪，可以生成 HTML
```

## 常见问题

### 1. pdf2image 安装失败

如果无法安装 pdf2image：
```bash
# 需要先安装 poppler
# macOS
brew install poppler

# Ubuntu/Debian
sudo apt-get install poppler-utils

# 然后安装 pdf2image
pip install pdf2image
```

### 2. ImageMagick 权限问题

如果 ImageMagick 无法转换 PDF：
```bash
# 编辑配置文件
sudo nano /etc/ImageMagick-6/policy.xml

# 找到这一行并注释掉：
# <policy domain="coder" rights="none" pattern="PDF" />

# 改为：
<policy domain="coder" rights="read|write" pattern="PDF" />
```

### 3. 图像质量问题

如果转换后的图像不清晰：
- 增加 DPI（如 300）
- 使用更高的 quality 参数（如 95）

### 4. 内存不足

如果处理大图像时内存不足：
- 减小 DPI
- 分批处理
- 限制图像最大尺寸

## 依赖项

```bash
# Python 包
pip install Pillow          # 图像处理
pip install pdf2image       # PDF 转换（可选）

# 系统工具
brew install imagemagick    # macOS
brew install poppler        # macOS (pdf2image 需要)

sudo apt-get install imagemagick  # Ubuntu/Debian
sudo apt-get install poppler-utils # Ubuntu/Debian
```
