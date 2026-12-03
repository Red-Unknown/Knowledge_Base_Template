---
title: LLM Wiki 架构：从检索解释器到知识编译器
aliases:
  - LLM Wiki
  - Knowledge Compiler
tags:
  - AI
  - KnowledgeBase
  - Architecture
last_updated: 2026-12-04
sources:
  - "[[Raw/Inbox/example-note|示例原始笔记：LLM Wiki 核心思路]]"
---

# LLM Wiki 架构：从检索解释器到知识编译器

## 核心定义

- **[Fact]** 传统 RAG 在每次提问时临时切片检索（解释器模式），而 LLM Wiki 模式由 Agent 作为 **Librarian & Curator** 在写入阶段持续将原始资料编译、去重并 Upsert 到结构化 Markdown Wiki 与 MOC 索引中。

## 机制原理

1. **五层资产解耦**：`Raw/` 保留只读原始证据，`Wiki/<Domain>/` 维护单页完整的稳定概念，`Atlas/` 维护 MOC 全景导航，`Journal/` 仅追加演化流水，`Projects/` 隔离实验与报告产物。
2. **Upsert 优先于碎片化**：同一主题的新增事实通过 `##` 章节增量合入既有词条，避免同类概念裂变为多篇碎片文档。
3. **事实等级标签**：正文显式区分 `[Fact]`、`[Observation]` 与 `[Heuristic]`，防止单次环境表象被误当作通用结论。

## 工程排错

- **[Heuristic]** 当 Vault 规模增长、多轮 Agent 协作容易丢失全局边界时，配合 `harness/` 工作台与 `check_workbench.py` 守门脚本，可防止工作台膨胀与状态漂移。
