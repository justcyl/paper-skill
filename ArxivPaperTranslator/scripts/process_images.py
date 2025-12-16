#!/usr/bin/env python3
"""
图像转换和优化脚本
将论文中的图像文件转换为web友好的PNG格式
"""

import os
import json
import sys
from pathlib import Path
from typing import List, Dict, Optional
from PIL import Image
import subprocess

def check_dependencies() -> Dict[str, bool]:
    """
    检查必要的依赖是否安装

    Returns:
        依赖状态字典
    """
    dependencies = {
        "PIL (Pillow)": True,  # 已导入
        "pdf2image": False,
        "ImageMagick": False,
    }

    # 检查 pdf2image
    try:
        from pdf2image import convert_from_path
        dependencies["pdf2image"] = True
    except ImportError:
        print("警告: pdf2image 未安装。PDF转换将使用ImageMagick。")

    # 检查 ImageMagick
    try:
        result = subprocess.run(["convert", "--version"],
                              capture_output=True, text=True)
        if "ImageMagick" in result.stdout:
            dependencies["ImageMagick"] = True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("警告: ImageMagick 未安装。某些格式可能无法转换。")

    return dependencies

def convert_pdf_to_png_pdf2image(pdf_path: str, output_path: str, dpi: int = 200) -> bool:
    """
    使用 pdf2image 将 PDF 转换为 PNG

    Args:
        pdf_path: PDF 文件路径
        output_path: 输出 PNG 路径
        dpi: 分辨率

    Returns:
        转换是否成功
    """
    try:
        from pdf2image import convert_from_path

        # 转换第一页（论文图片通常只有一页）
        images = convert_from_path(pdf_path, dpi=dpi, first_page=1, last_page=1)

        if images:
            images[0].save(output_path, 'PNG')
            print(f"转换成功 (pdf2image): {Path(pdf_path).name} -> {Path(output_path).name}")
            return True
        else:
            print(f"警告: {pdf_path} 中没有找到页面")
            return False

    except Exception as e:
        print(f"pdf2image 转换错误 {pdf_path}: {e}")
        return False

def convert_with_imagemagick(input_file: str, output_file: str, dpi: int = 200) -> bool:
    """
    使用 ImageMagick 转换图像

    Args:
        input_file: 输入文件路径
        output_file: 输出文件路径
        dpi: 分辨率

    Returns:
        转换是否成功
    """
    try:
        # 对于 PDF 文件，使用更高的 density 参数
        if input_file.lower().endswith('.pdf'):
            cmd = [
                'convert',
                '-density', str(dpi),
                input_file,
                '-quality', '90',
                '-flatten',
                output_file
            ]
        else:
            cmd = [
                'convert',
                input_file,
                '-density', str(dpi),
                '-quality', '90',
                output_file
            ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print(f"转换成功 (ImageMagick): {Path(input_file).name} -> {Path(output_file).name}")
            return True
        else:
            print(f"ImageMagick 转换错误 {input_file}: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print(f"ImageMagick 转换超时: {input_file}")
        return False
    except Exception as e:
        print(f"ImageMagick 转换异常 {input_file}: {e}")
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
        file_size = Path(output_path).stat().st_size
        max_size_bytes = max_size_mb * 1024 * 1024

        while file_size > max_size_bytes and quality > 50:
            quality -= 5

            # 对于 PNG，可以考虑降低分辨率
            if quality < 70:
                width, height = img.size
                new_width = int(width * 0.9)
                new_height = int(height * 0.9)
                img = img.resize((new_width, new_height), Image.LANCZOS)

            img.save(output_path, 'PNG', optimize=True, quality=quality)
            file_size = Path(output_path).stat().st_size

        final_size_mb = file_size / (1024 * 1024)
        print(f"优化完成: {Path(image_path).name} -> {Path(output_path).name} ({final_size_mb:.2f} MB)")
        return True

    except Exception as e:
        print(f"优化图像错误 {image_path}: {e}")
        return False

def get_image_info(image_path: str) -> Optional[Dict]:
    """
    获取图像信息

    Args:
        image_path: 图像文件路径

    Returns:
        图像信息字典或 None
    """
    try:
        img = Image.open(image_path)
        width, height = img.size
        size_bytes = Path(image_path).stat().st_size

        return {
            "width": width,
            "height": height,
            "size_bytes": size_bytes,
            "format": img.format,
            "mode": img.mode
        }
    except Exception as e:
        print(f"获取图像信息错误 {image_path}: {e}")
        return None

def process_images(arxiv_id: str) -> Dict:
    """
    处理所有图像

    Args:
        arxiv_id: ArXiv ID

    Returns:
        图像映射字典
    """
    base_dir = Path(f"/Users/chenyl/project/paper-skill/ArxivPaperTranslator/output/arxiv_{arxiv_id}")
    source_dir = base_dir / "01_source"
    output_dir = base_dir / "04_assets/images"

    # 创建输出目录
    output_dir.mkdir(parents=True, exist_ok=True)

    # 检查依赖
    dependencies = check_dependencies()
    print("依赖检查:")
    for dep, available in dependencies.items():
        status = "✓ 可用" if available else "✗ 不可用"
        print(f"  {dep}: {status}")

    # 读取文件清单
    file_list_path = source_dir / "file_list.json"
    if not file_list_path.exists():
        print(f"错误: 文件清单不存在: {file_list_path}")
        return {}

    with open(file_list_path, 'r') as f:
        file_list = json.load(f)

    image_mapping = {
        "images": [],
        "statistics": {
            "total_images": 0,
            "converted": 0,
            "failed": 0,
            "total_size_mb": 0.0
        },
        "dependencies": dependencies
    }

    # 处理每个图像文件
    for img_info in file_list.get("image_files", []):
        original_path = source_dir / img_info["path"]

        if not original_path.exists():
            print(f"警告: 文件不存在: {original_path}")
            image_mapping["statistics"]["failed"] += 1
            image_mapping["statistics"]["total_images"] += 1
            continue

        # 生成输出文件名
        output_filename = original_path.stem + ".png"
        output_path = output_dir / output_filename

        # 转换或复制
        success = False
        file_ext = original_path.suffix.lower()

        print(f"\n处理: {original_path.name}")

        if file_ext == '.pdf':
            # PDF 转 PNG
            if dependencies["pdf2image"]:
                success = convert_pdf_to_png_pdf2image(str(original_path), str(output_path))
            elif dependencies["ImageMagick"]:
                success = convert_with_imagemagick(str(original_path), str(output_path))
            else:
                print(f"错误: 没有可用的PDF转换工具")
                success = False

        elif file_ext in ['.png', '.jpg', '.jpeg']:
            # 优化现有图像
            success = optimize_image(str(original_path), str(output_path))

        elif file_ext == '.eps':
            # EPS 需要 ImageMagick
            if dependencies["ImageMagick"]:
                success = convert_with_imagemagick(str(original_path), str(output_path))
            else:
                print(f"错误: ImageMagick 未安装，无法转换EPS文件")
                success = False

        elif file_ext == '.svg':
            # SVG 需要 ImageMagick
            if dependencies["ImageMagick"]:
                success = convert_with_imagemagick(str(original_path), str(output_path))
            else:
                print(f"错误: ImageMagick 未安装，无法转换SVG文件")
                success = False

        else:
            print(f"警告: 不支持的文件格式: {file_ext}")
            success = False

        if success and output_path.exists():
            # 获取图像信息
            img_info_dict = get_image_info(str(output_path))
            if img_info_dict:
                image_mapping["images"].append({
                    "original_path": str(img_info["path"]),
                    "processed_path": f"04_assets/images/{output_filename}",
                    "width": img_info_dict["width"],
                    "height": img_info_dict["height"],
                    "size_bytes": img_info_dict["size_bytes"],
                    "format": img_info_dict["format"],
                    "original_format": file_ext[1:] if file_ext else "unknown"
                })

                image_mapping["statistics"]["converted"] += 1
                image_mapping["statistics"]["total_size_mb"] += img_info_dict["size_bytes"] / (1024 * 1024)
            else:
                print(f"警告: 无法获取图像信息: {output_path}")
                image_mapping["statistics"]["failed"] += 1
        else:
            print(f"失败: {original_path.name}")
            image_mapping["statistics"]["failed"] += 1

        image_mapping["statistics"]["total_images"] += 1

    # 保存映射文件
    mapping_file = base_dir / "04_assets/image_mapping.json"
    with open(mapping_file, 'w') as f:
        json.dump(image_mapping, f, indent=2, ensure_ascii=False)

    print(f"\n映射文件已保存: {mapping_file}")

    return image_mapping

def main():
    """主函数"""
    if len(sys.argv) != 2:
        print("用法: python process_images.py <arxiv_id>")
        print("示例: python process_images.py 2506.00886")
        sys.exit(1)

    arxiv_id = sys.argv[1]

    print(f"开始处理图像: arXiv:{arxiv_id}")
    print("=" * 60)

    result = process_images(arxiv_id)

    print("\n" + "=" * 60)
    print("图像处理完成!")
    print(f"总计: {result['statistics']['total_images']} 个图像")
    print(f"成功: {result['statistics']['converted']} 个")
    print(f"失败: {result['statistics']['failed']} 个")
    print(f"总大小: {result['statistics']['total_size_mb']:.2f} MB")

    if result['statistics']['failed'] > 0:
        print("\n警告: 有图像转换失败，请检查依赖是否安装完整")
        print("建议安装:")
        print("  pip install pdf2image Pillow")
        print("  brew install imagemagick poppler  # macOS")
        print("  sudo apt-get install imagemagick poppler-utils  # Ubuntu/Debian")

    print("\n输出目录:")
    base_dir = Path(f"/Users/chenyl/project/paper-skill/ArxivPaperTranslator/output/arxiv_{arxiv_id}")
    print(f"  图像: {base_dir / '04_assets/images/'}")
    print(f"  映射: {base_dir / '04_assets/image_mapping.json'}")

if __name__ == "__main__":
    main()