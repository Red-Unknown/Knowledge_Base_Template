---
title: "大模型---RAG的三种检索策略"
source: "https://blog.csdn.net/weixin_69884785/article/details/160417772"
author:
  - "[[weixin_69884785]]"
published: 2026-04-24
created: 2026-04-24
description: "文章浏览阅读151次。一.MQE1.常见的MQE2.MQE的局限二.HyDE（假设文档嵌入）1.HyDE的适用场景2.HyDE的局限三.统一扩展检索框架1.系统层统一2.模型层统一"
tags:
  - "clippings"
---
**目录**

[一.MQE](#%E4%B8%80.MQE)

[1.常见的MQE](#1.%E5%B8%B8%E8%A7%81%E7%9A%84MQE)

[2.MQE的局限](#2.MQE%E7%9A%84%E5%B1%80%E9%99%90)

[二.HyDE（假设文档嵌入）](#%E4%BA%8C.HyDE%EF%BC%88%E5%81%87%E8%AE%BE%E6%96%87%E6%A1%A3%E5%B5%8C%E5%85%A5%EF%BC%89)

[1.HyDE的适用场景](#1.HyDE%E7%9A%84%E9%80%82%E7%94%A8%E5%9C%BA%E6%99%AF)

[2.HyDE的局限](#2.HyDE%E7%9A%84%E5%B1%80%E9%99%90)

[三.统一扩展检索框架](#%E4%B8%89.%E7%BB%9F%E4%B8%80%E6%89%A9%E5%B1%95%E6%A3%80%E7%B4%A2%E6%A1%86%E6%9E%B6)

[1.系统层统一](#1.%E7%B3%BB%E7%BB%9F%E5%B1%82%E7%BB%9F%E4%B8%80)

[2.模型层统一](#2.%E6%A8%A1%E5%9E%8B%E5%B1%82%E7%BB%9F%E4%B8%80)

---

RAG场景下，因为用户问题经常是口语化、模糊化、跨领域的，而检索器又可能是稠密向量、稀疏BM25，或二者混合，所以要自动给原始查询补充具有相近语义的新特征。这就引出了 **查询扩展** 策略。

##### 一.MQE

MQE的核心思想就是：给定一个问题，用LLM生成一组不同版本的查询；对每个查询分别检索；最后返回去重后的文档并集。

例如，原始问题为“如何提高睡眠质量?”，LLM可能生成：“改善睡眠的有效方法有哪些?”“怎样获得更深的夜间休息?”“睡眠质量差，如何调整?”，生成这些不同版本的目的，是为了在后续的检索环节中，让每个变体查询分别去检索文档。由于不同表述可能匹配到不同的文档，最后将所有检索结果合并、去重，就能获得更全面的文档集合，从而提高检索的召回率，减少因单一查询表述不当而漏掉相关信息的风险。

> 输入原始query-->生成n个语义相关但视角不同的query rewrite-->对每个rewrite单独检索-->合并候选文档-->rerank（可选）后送给生成模型。

###### 1.常见的MQE

（1）最直接的方法就是多生成几个等义改写的query。

**（2）RAG-Fusion：**

RAG-Fusion在多query的基础上，引入 RRF（Reciprocal Rank Fusion）来做融合。它不是简单把多路结果并起来，而是按各路检索中的排名给文档累计 reciprocal rank 分数，再统一排序。

如下图所示，原始问题通过LLM生成多个查询，每个查询分别检索文档，再把多路的检索结果融合重排，最后将融合后的证据送给LLM生成最终答案。

![](https://i-blog.csdnimg.cn/direct/e15ae90ac72f44c0b118d00290aca573.png)

RRF的常见写法：

![](https://i-blog.csdnimg.cn/direct/07edcb3012cb41f88efa59ccd6441b73.png)

**（3）DMQR-RAG：**

DMQR-RAG 比 RAG-Fusion 更进一步，它不是只追求多个 query，而是强调 diverse multi-query rewriting。论文提出了四种不同信息层级的 rewriting strategy，并且还有一个自适应策略选择模块，目标是在尽量少的 rewrite 次数下拿到更好的检索和回答效果。

参考论文：

[2411.13154v1](https://arxiv.org/pdf/2411.13154v1 "2411.13154v1")

**（4）QA-Expand：** QA-Expand不是简单改写原问题，而是① 先从原问题生成多个相关问题；② 再为这些问题生成对应的pseudo-answers；③ 再通过feedback model重写和过滤这些答案；④ 用它们去增强检索。

如下图所示，用户最初的查询比较宽泛，Questioning模块会把原问题拆成多个更具体的子问题，这些子问题来自不同的提问维度，不是简单改写同义句。Answering模块会针对每个子问题先生成一个回答，即pseudo-answers；Decision & Rewriting模块会对这些回答做判断，是保留还是丢弃还是改写，图中的A2就是改写后保留。

![](https://i-blog.csdnimg.cn/direct/81044ac015264f57a15167d1e3af3aaa.png)

<