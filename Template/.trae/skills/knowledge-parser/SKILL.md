---
name: "knowledge-parser"
description: "将网页/PDF/PPT内容导入到Obsidian知识库中"
---

# 知识库解析器（Knowledge Parser）

此技能用于将网页、PDF、PPT内容导入到你的Obsidian知识库中。

## 使用场景

在以下情况下调用此技能：
- 将网络文章保存到知识库
- 将本地PDF/PPT文档转换为Markdown
- 将在线内容导入Obsidian
- 将网页剪藏或书签到笔记中
- 将互联网上的研究资料添加到知识库

## 功能

### 1. 网页解析
- 获取和解析网页内容
- 从网页中提取主要内容
- 为Obsidian格式化内容（Markdown）
- 创建正确的链接和元数据

### 2. PDF/PPT解析
- PDF: 使用 MarkItDown 解析
- PPT: 使用 pptx2md 解析（不保存图片）
- 批量转换支持

## 使用方法

### 环境准备
```bash
conda activate parser
```

### 命令行用法

**解析单个文件：**
```bash
python e:\Obsidian\KnowledgeBase\Template\parser\utils\parser.py <input_file> -o <output_dir>
```

**解析整个目录：**
```bash
python e:\Obsidian\KnowledgeBase\Template\parser\utils\parser.py <input_dir> -o <output_dir>
```

### 参数说明
- `input`: 输入文件或目录路径
- `-o, --output`: 输出目录（可选，默认当前目录）

### 示例

```bash
# 解析单个PDF
python e:\Obsidian\KnowledgeBase\Template\parser\utils\parser.py "文档.pdf" -o "e:\Obsidian\KnowledgeBase\Template\raw"

# 解析单个PPT
python e:\Obsidian\KnowledgeBase\Template\parser\utils\parser.py "课件.pptx" -o "e:\Obsidian\KnowledgeBase\Template\raw"

# 批量解析目录
python e:\Obsidian\KnowledgeBase\Template\parser\utils\parser.py "e:\Obsidian\KnowledgeBase\Template\parser\raw(ppt\pdf)" -o "e:\Obsidian\KnowledgeBase\Template\raw"
```

## 输出

- 解析后的 .md 文件会保存到指定的输出目录
- 文件名与原文件同名（仅扩展名改变）
