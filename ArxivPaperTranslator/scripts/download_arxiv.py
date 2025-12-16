#!/usr/bin/env python3
"""
下载ArXiv论文源码包
"""

import requests
import tarfile
import io
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import sys
import re

def extract_arxiv_id(input_str: str) -> str:
    """从各种格式提取ArXiv ID"""
    patterns = [
        r'(\d{4}\.\d{4,5})',  # 2301.12345
        r'arxiv\.org/abs/(\d{4}\.\d{4,5})',  # URL
    ]
    for pattern in patterns:
        match = re.search(pattern, input_str)
        if match:
            return match.group(1)
    raise ValueError(f"Invalid ArXiv ID: {input_str}")

def download_arxiv_source(arxiv_id: str, output_dir: str):
    """下载ArXiv源码"""
    url = f"https://arxiv.org/e-print/{arxiv_id}"

    print(f"Downloading from {url}...")
    response = requests.get(url, timeout=60)
    response.raise_for_status()

    # 保存原始压缩包
    tar_path = Path(output_dir) / "source_package.tar.gz"
    tar_path.write_bytes(response.content)

    # 解压
    with tarfile.open(fileobj=io.BytesIO(response.content), mode='r:*') as tar:
        tar.extractall(path=output_dir)

    print(f"Extracted to {output_dir}")
    return tar_path

def fetch_metadata(arxiv_id: str) -> dict:
    """获取ArXiv元数据"""
    api_url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}"
    response = requests.get(api_url, timeout=30)
    response.raise_for_status()

    root = ET.fromstring(response.content)
    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    entry = root.find('atom:entry', ns)

    if entry is None:
        raise ValueError(f"ArXiv ID {arxiv_id} not found")

    return {
        "arxiv_id": arxiv_id,
        "title": entry.find('atom:title', ns).text.strip(),
        "authors": [
            author.find('atom:name', ns).text
            for author in entry.findall('atom:author', ns)
        ],
        "abstract": entry.find('atom:summary', ns).text.strip(),
        "published": entry.find('atom:published', ns).text,
        "updated": entry.find('atom:updated', ns).text,
        "categories": [
            cat.get('term')
            for cat in entry.findall('atom:category', ns)
        ]
    }

def find_main_tex_file(source_dir: str) -> str:
    """查找主LaTeX文件"""
    source_path = Path(source_dir)

    # 查找所有.tex文件
    tex_files = list(source_path.rglob("*.tex"))

    if not tex_files:
        raise FileNotFoundError(f"No .tex files found in {source_dir}")

    # 优先级：main.tex > ms.tex > paper.tex > 内容最多的文件
    priority_names = ["main.tex", "ms.tex", "paper.tex"]

    for name in priority_names:
        for tex_file in tex_files:
            if tex_file.name.lower() == name:
                return str(tex_file.relative_to(source_path))

    # 如果没有找到优先级文件，选择内容最多的文件
    largest_file = None
    largest_size = 0

    for tex_file in tex_files:
        size = tex_file.stat().st_size
        if size > largest_size:
            largest_size = size
            largest_file = tex_file

    return str(largest_file.relative_to(source_path))

def generate_file_list(source_dir: str) -> dict:
    """生成文件清单"""
    source_path = Path(source_dir)

    file_list = {
        "tex_files": [],
        "image_files": [],
        "bib_files": [],
        "other_files": []
    }

    for file in source_path.rglob("*"):
        if file.is_file():
            rel_path = str(file.relative_to(source_path))

            if file.suffix == ".tex":
                file_list["tex_files"].append(rel_path)
            elif file.suffix.lower() in [".pdf", ".png", ".jpg", ".jpeg", ".eps", ".ps"]:
                file_list["image_files"].append({
                    "path": rel_path,
                    "size": file.stat().st_size
                })
            elif file.suffix == ".bib":
                file_list["bib_files"].append(rel_path)
            else:
                file_list["other_files"].append(rel_path)

    return file_list

def main():
    if len(sys.argv) != 2:
        print("Usage: python download_arxiv.py <arxiv_id>")
        sys.exit(1)

    arxiv_id = extract_arxiv_id(sys.argv[1])

    # 获取项目根目录（脚本在 scripts/ 目录中）
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    output_dir = project_root / "output" / f"arxiv_{arxiv_id}" / "01_source"

    # 创建目录
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        # 1. 下载源码
        print(f"Downloading ArXiv paper {arxiv_id}...")
        tar_path = download_arxiv_source(arxiv_id, str(output_dir))

        # 2. 获取元数据
        print("Fetching metadata...")
        metadata = fetch_metadata(arxiv_id)

        metadata_path = output_dir / "metadata.json"
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        print(f"Metadata saved to {metadata_path}")

        # 3. 查找主文件
        print("Finding main LaTeX file...")
        main_file = find_main_tex_file(str(output_dir))
        print(f"Main file found: {main_file}")

        # 4. 生成文件清单
        print("Generating file list...")
        file_list = generate_file_list(str(output_dir))

        file_list_path = output_dir / "file_list.json"
        with open(file_list_path, "w", encoding="utf-8") as f:
            json.dump(file_list, f, indent=2)
        print(f"File list saved to {file_list_path}")

        print("\n" + "="*50)
        print(f"✅ Download and extraction complete!")
        print(f"📄 ArXiv ID: {arxiv_id}")
        print(f"📦 Source package: {tar_path}")
        print(f"📋 Main LaTeX file: {main_file}")
        print(f"📊 Files: {len(file_list['tex_files'])} .tex, {len(file_list['image_files'])} images")
        print("="*50)

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()