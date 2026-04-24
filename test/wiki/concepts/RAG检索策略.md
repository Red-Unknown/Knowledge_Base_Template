---
title: "RAG 检索策略"
tags:
  - AI
  - RAG
  - 检索
last_updated: 2026-04-24
---

本文介绍 RAG 系统中的三种主要检索增强策略。

## 1. MQE（多查询扩展）

Multi-Query Expansion 的核心思想：给定一个问题，用 LLM 生成一组不同版本的查询，对每个查询分别检索，最后返回去重后的文档并集。

### 常见方法

- **RAG-Fusion**：多 query + RRF（Reciprocal Rank Fusion）融合排序
- **DMQR-RAG**：多样化查询重写，自适应策略选择
- **QA-Expand**：生成子问题和伪答案增强检索

## 2. HyDE（假设文档嵌入）

Hypothetical Document Embeddings，用 LLM 生成"假设文档"，用假设文档去检索真实文档。

## 3. 统一扩展检索框架

系统层和模型层的统一扩展方案。

## 相关主题

- [[RAG检索增强生成]]
- [[LLM Wiki]]
