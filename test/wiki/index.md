---
title: "知识库索引"
tags:
  - index
last_updated: 2026-04-24
---

# 知识库索引

这是 LLM Wiki 知识库的主索引，基于 [[LLM Wiki]] 架构模式构建。

## 📁 概念（Concepts）

### AI 与大模型
- [[RAG检索增强生成]] - 检索增强生成技术
- [[LLM Wiki]] - Karpathy 提出的知识库架构
- [[RAG检索策略]] - RAG 的三种检索策略
- [[大模型幻觉]] - 大模型幻觉问题与解决
- [[数据泄露]] - 大模型数据安全问题
- [[FinSage]] - 多模态财务问答 RAG 系统

### 知识管理
- [[个人知识管理]] - PKM 方法与工具

## 📁 实体（Entities）

- [[Andrej Karpathy]] - AI 研究者，LLM Wiki 提出者
- [[Obsidian]] - 笔记软件，LLM Wiki 的 IDE

## 📁 来源（Sources）

原始资料保存在 `raw/` 目录中。

## 🏗️ 架构

```
raw/          # 原始资料（不可变）
wiki/
  concepts/   # 概念页面
  entities/   # 实体页面
  sources/    # 来源摘要
  index.md    # 本索引
outputs/      # 生成的内容
```

## 🔄 最近更新

- 2026-04-24: 初始化知识库，创建 wiki 结构
