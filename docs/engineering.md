# 工程与环境规范

本文件在涉及知识库环境、文本编码、版本控制与文件归档时读取。

## 1. 运行环境与版本控制

- **仓库性质**：Obsidian 个人知识库（Obsidian Vault）。仓库根目录即 Vault 根目录。
- **版本控制**：Git。`AGENTS.md`、`docs/`、`harness/`（除 `harness/.reviews/` 等临时运行态）与知识库正文均纳入版本跟踪；`.obsidian/workspace*`、`.codex/`、`.trae/`、`__pycache__/`、`.codegraph/`、`.worktrees/` 由 `.gitignore` 排除。

## 2. 文本编码

- 知识库内所有 Markdown、JSON、YAML Frontmatter 及配置文件统一保存为 **UTF-8 无 BOM**。
- 读写文本时显式指定 UTF-8（例如 Python 传 `encoding="utf-8"`，PowerShell 使用 `Get-Content -Encoding UTF8`）。
- Windows 终端运行 Python 脚本前建议加 `-X utf8`（或 `$env:PYTHONUTF8=1`），确保中文输出不乱码。

## 3. 文件路径与命名规范

- **双链语法**：使用 Obsidian 内部链接格式 `[[路径/文件名|显示别名]]` 或 `[[文件名]]`。
- **知识域命名**：严格遵循通用技术域英文全称（如 `AI`, `Computer-Networks`, `Git`, `Storage`），禁止拼音命名或近义并存（如 `Network/` 与 `Networks/`）。
- **多媒体附件**：截图、抓包文件、排障日志附件统一放置在对应笔记本下的 `Raw/<Notebook>/attachments/` 目录，禁止随意丢弃在根目录或知识域正文目录中。
- **正文只读与不可变性**：`Raw/` 原始笔记只允许补全 YAML Frontmatter，严禁润色或重写正文；`Journal/` 更新日志只追加条目，严禁篡改或覆盖历史。
