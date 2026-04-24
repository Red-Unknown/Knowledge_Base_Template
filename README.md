# Knowledge Base

基于 LLM Wiki 的个人知识库管理系统。

## 项目结构

```
KnowledgeBase/
├── Template/           # 知识库模板
│   ├── .trae/         # Trae AI 技能配置
│   │   └── skills/   # 技能定义
│   │       ├── knowledge-assistant/
│   │       ├── knowledge-manager/
│   │       └── knowledge-parser/
│   └── parser/       # 解析器工具
├── test/              # 实际使用的知识库
│   ├── raw/           # 原始数据
│   ├── wiki/          # 整理后的 wiki
│   └── outputs/      # 生成的报告
```

## 快速开始

### 1. 克隆模板

```bash
# 克隆本仓库
git clone <repository-url>
```

### 2. 初始化知识库

```bash
# 创建新的知识库目录
cp -r Template <你的知识库名称>
cd <你的知识库名称>
```

### 3. 使用 Git 追踪变更

```bash
# 查看 raw 目录的变更
git status raw/

# 查看修改的文件
git diff --name-only HEAD -- raw/
```

## 目录说明

| 目录 | 用途 |
|------|------|
| `raw/` | 原始数据（待解析的文章、笔记等） |
| `wiki/` | 整理后的知识页面（由 Agent 维护） |
| `outputs/` | 生成的答案、报告、分析 |

## 技术栈

- **知识管理**: Obsidian + LLM Wiki
- **AI 助手**: Trae Agent
- **版本控制**: Git
- **解析工具**: Python

## 许可证

MIT License
