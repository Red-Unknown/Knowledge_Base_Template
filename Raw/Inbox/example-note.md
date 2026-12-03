---
title: 示例原始笔记：LLM Wiki 核心思路
source: example
captured_at: 2026-12-04
status: curated
---

# 示例原始笔记：LLM Wiki 核心思路

- 相比每次问答临时做向量切片检索，维护一个持续演化的结构化 Markdown 知识库更能保留跨文档脉络和概念边界。
- 关键约束：
  1. 原始输入保持不可变，方便溯源。
  2. 概念页按领域聚合并采用 Upsert 更新，避免碎片化。
  3. 用 Harness 工作台和守门脚本约束 Agent 的上下文入口与状态回流。
