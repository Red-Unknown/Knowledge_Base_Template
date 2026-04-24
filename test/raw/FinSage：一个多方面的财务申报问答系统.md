---
title: "FinSage：一个多方面的财务申报问答系统"
source: "https://arxiv.org/html/2504.14493v3"
author:
published:
created: 2026-04-24
description:
tags:
  - "clippings"
---
王欣宇 <sup>1,2</sup> ，志俊池 <sup>1,3</sup> ，泰正涵 <sup>1,3</sup> 董森国 <sup>1,4</sup> ，李木志 <sup>5</sup> 李朱红 <sup>1,6</sup> ，  
贺琳 [^1] ，玉辰华 <sup>1,2</sup> 彭鲁 <sup>7</sup> 王素宇辰 <sup>7,8</sup> 吴义鸿 <sup>7</sup> 黄杰瑞 <sup>7,8</sup> ，田景睿 <sup>9</sup> ，凤然 莫 <sup>7</sup> 翠玉飞 <sup>2,10</sup> ，凌周 <sup>11</sup> <sup>1</sup> SimpleWay.AI <sup>2</sup> 麦吉尔大学 <sup>3</sup> 多伦多大学 <sup>4</sup> 波士顿大学  
<sup>5</sup> 香港中文大学 <sup>6</sup> 杜克大学 <sup>7</sup> 蒙特利尔大学 <sup>8</sup> 米拉——魁北克人工智能研究所  
<sup>9</sup> 加州大学洛杉矶分校 <sup>10</sup> 诺亚方舟实验室 <sup>11</sup> CG矩阵科技有限公司 [xinyu.wang5@mail.mcgill.ca，ferris.chi@mail.utoronto.ca](mailto:xinyu.wang5@mail.mcgill.ca,%20ferris.chi@mail.utoronto.ca)

###### 摘要。

在现实环境中利用大型语言模型，通常需要利用领域特定的数据和工具，以遵循为可接受使用的复杂法规。在金融领域，现代企业越来越依赖检索增强生成（RAG）系统来应对财务文件工作流程中的复杂合规要求。 然而，现有解决方案难以涵盖数据（如文本、表格、图表）的固有异质性以及金融申报中监管标准不断演变的特性，导致关键信息提取的准确性受到影响。 我们提出FinSage框架作为解决方案，采用多方面RAG框架，专为多模态财务文件中的监管合规分析量身定制。FinSage引入了三个创新组件：（1）一个多模态预处理流水线，统一多种数据格式并生成块级元数据摘要;（2）多路径稀疏密集检索系统，辅以查询扩展（HyDE）和元数据感知语义搜索;（3）通过直接偏好优化（DPO）微调的领域专用重新排序模块，优先处理合规关键内容。大量实验表明，FinSage在75个专家策划的问题中，成功召回率达到92.51%，其准确率比FinanceBench问答数据集中最佳基线方法高出24.06%。此外，FinSage已成功作为金融问答代理在在线会议中应用，已服务超过1200人。

LLM、信息检索、文档预处理、大型语言模型、检索增强生成、生成模型、合成数据集、生成检索

![请参见说明](https://arxiv.org/html/2504.14493v3/x1.png)

图1。 我们提议 的FinSage 概述。

## 1.简介

在现实世界中，各种监管限制定义了工具和系统如何被允许整合进现代工作流程，这使得大型语言模型（LLMs）等技术在完成特定任务中直接发挥作用的方式变得更加复杂。其中一个领域是金融领域，遵守法规对于降低法律风险和维护利益相关者信心至关重要。然而，金融监管会随着时间演变，即使是结构完善、拥有专门团队的机构也面临复杂且重大的挑战 [^36] [^35]. 更实际地说，这些挑战促使人们对能够高效检索和分析财务文件合规相关信息的问答（QA）系统的需求强烈 [^38] ，希望减少人工劳动力并最小化人为错误。此类系统通常需要集成检索增强生成（RAG），使机器学习驱动的系统能够直接搜索数据库，提取有助于更强决策的相关信息。

然而，尽管RAG系统在一般LLM可靠性和推理方面已被证明有帮助，但由于领域本身的限制，整合进财务合规任务可能较为困难。首先，财务申报结合了非结构化文本（叙述性披露）、半结构化数据（表格、图表）和上下文元数据——这是一种多模态组合，传统以文本为中心的检索架构无法连贯处理，导致上下文表示碎片化或不完整 [^43] [^32] [^47] [^42]. 接下来，虽然现有的RAG系统主要采用密集反演 [^20] [^44] 或稀疏词汇匹配 [^33] 这些方法可能因需要特定领域的微调或无法捕捉隐含的调控关系而失败 [^18] [^46] [^39]. 最后，现有的检索方法常常依赖于语义相似度而非特定领域的标准对相关段落进行排序，这导致推理错误或不完整的风险 [^6] [^7] [^2]. 这些限制共同削弱了自动化合规工作流程的精准性和问责性，使企业面临运营和监管风险。

作为应对这些挑战的解决方案，我们引入了FinSage，一个端到端的金融问答框架，优化了合规性，利用金融数据的异构性质提升推理能力。如图1所示，FinSage由三个核心组件组成：（1）财务申报预处理（FFP）流水线，（2）多路径检索（MPR）流水线，（3）领域专用文档重新排序器，共同克服了前述多模态文件领域无关检索和排名模糊性的挑战。 首先，FFP模块通过将文本、表格和图表统一为结构化向量数据库，通过特定模态编码器解决金融文件中的多模态异质性。 接下来，MPR模块通过两种定制化的领域感知策略补充传统的稠密/稀疏检索，确保对显式和隐式域特定关系的强有力覆盖。 最后，文档重新排序器通过直接偏好优化（DPO）解决精度限制 [^50] 优先处理包含法律重要短语（如“重大弱点”或“不合规”）的块，并抑制无关语义匹配。通过共同优化检索多样性和精度，FinSage为合规关键的财务质量保证系统建立了新的范式。实验结果表明，FinSage在金融监管合规任务中显著优于传统RAG方法，为金融机构提供了实用且可扩展的解决方案。总结来说，我们的贡献如下：

- 我们提出了一套端到端的财务质量保证系统，整合了预处理、检索和重新排序，为合规提供强有力的解决方案。
- 我们解决了多模态财务文件处理和领域特定问答中的关键挑战，弥合传统RAG模型与合规应用之间的鸿沟。
- 我们开展大量实验和消融研究，评估检索、重新排序和反应生成机制的有效性，分析不同检索路径和重新排序策略的影响。

![请参见说明](https://arxiv.org/html/2504.14493v3/x2.png)

图2。 完整的 FinSage RAG 流水线。系统处理用户查询并将其拆分为子查询。对于每个子查询，通过多路径检索多个块，然后通过连接相邻块展开这些块，扩展为候选捆集。重新排序后，最相关的块及其捆绑包被包含用于生成答案。

## 2.相关工作

### 2.1.检索增强生成

尽管大型语言模型（LLMs）在实证表现上表现优异，但其固定参数大小固有地存在瓶颈，限制了其存储事实知识的能力，这会影响其在特定任务中的表现。检索增强生成（RAG） [^10] [^28] 作为解决方案，通过整合LLM可通过外部数据库检索访问的外部知识而出现。检索模块首先从新闻、学术论文或社交媒体等来源中选择相关文档，然后与输入查询结合，输入语言模型生成回答。该方法利用模型内部内存和检索语料库 [^51] ，确保输出更准确且符合上下文。

近期研究探讨了各种改进，比如反馈代币以提升相关性 [^4] ，自指知识获取 [^41] ，迭代自反馈 [^26] ，以及领域特定的层级结构 [^40]. 在初始查询缺乏足够细节的情况下，生成式检索通过生成查询或综合段落，增强信息检索，超越传统关键词搜索 [^31] [^23] [^3]. 一些研究进一步利用多头RAG从不同来源提取信息 [^7] [^42] ，旨在通过基于数量的检索最大化答案准确性。另一些则专注于通过质量检索提升答案准确性，利用重新排序器 [^17] [^14] [^22] 以保持高答案的相关性。

### 2.2.多模态检索

信息不受限于文本，这意味着来自不同模态的知识可以用于提升推理能力。一些方法，如MuRAG [^12] 以及生成检索框架 [^27] 通过多模态记忆、生成检索和知识引导解码，提升检索能力，提升多模态质量保证任务的性能。其他，包括VisRAG [^45] 以及工业应用的多模态RAG [^32] 探索视觉语言模型以保留文档结构并提高检索准确性，尤其是在工业和文档密集环境中。

### 2.3.金融数据检索

尽管近期有所进展，RAG-LLM系统在财务申报方面仍然不成熟。 [^16] 推出了FinanceBench，一个专门为财务文件理解设计的数据集。在此基础上，推出了无结构化 [^18] 探讨了不同的分块策略以提升财务文件处理。 [^37] 提出建立RAG流水线以促进财务报告中的检索。然而，现有方法仍面临重大挑战：难以处理复杂的多模态信息——如图表——且其基于跨编码器的简单重排序器常缺乏精确性，对检索性能产生负面影响。

## 3.方法论

为了可靠地使用 RAG 进行财务文件处理，系统必须解决三个基本挑战：（1）处理多模态数据，如表格、图表和结构化文本;（2）从多个来源中提取全面的相关信息;（3）通过有效总结和推理检索内容，生成准确准确的回答。为应对这些挑战，我们提出了 FinSage，一个面向合规性的端到端金融质量保证系统。

本节介绍了FinSage的三个关键组件，分别针对金融RAG中的具体挑战设计（见图2）。第3.1节介绍财务申报预处理流程（FFP），该流程将财务文件转换为结构化的机器可读格式，同时丰富其语义内容。第3.2节详细介绍了多路径检索流水线（MPR），通过整合多种检索策略提升检索准确性和上下文相关性。第3.3节讨论了文档重新排序器，它通过细化和优先排序最相关的文档块来提高检索精度。

![请参见说明](https://arxiv.org/html/2504.14493v3/x3.png)

图3。 FinSage FFP 流程。 文本编码： PDF 解析工具提取多模态块（文本、图表）、然后利用大型语言模型（LLM）转换为文本表示。 语义增强： 文本表示进一步完善，包括：（a）通过成对相似性比较消除冗余块，（b）解决字幕部分内的共引用，以及（c）生成基于字幕章节的摘要作为元数据。这些丰富的块随后嵌入向量数据库以供进一步处理。

### 3.1. Financial Filings Pre-processing pipeline

We create a Financial Filings Pre-processing (FFP) pipeline to convert multi-modal financial filings into machine-readable text chunks. Figure 3 illustrates how FFP operates in two steps: textual encoding and semantic enhancement.

Formally, let $\mathcal{C}$ denote the original set of multi-modal chunks extracted from a financial document, divided based on its chapters and a pre-defined token length. Each chunk $s_{i}=\left(t_{i},m_{i}\right)\in\mathcal{C}$ consists of raw content $t_{i}$ and metadata $m_{i}$ . The goal of the FFP is to transform chunks in $\mathcal{C}$ into $\tilde{\mathcal{C}}$ , a self-contained and condensed format that is better suited for downstream information retrieval tasks.

##### Textual Encoding of Multi-Modal Documents.

The FFP pipeline first converts multi-modal financial documents into structured, machine-readable textual formats. Following the natural reading order, we use open-source PDF parsing tools, such as MinerU [^13], to decompose each document into a sequence of chunks. Each chunk is labeled with its corresponding type (i.e., text, figure, or table). Inspired by [^18], we further transform figure and table chunks into descriptive textual narratives with large vision-language models. Specifically, figures are converted into structured captions summarizing their key insights, while tables are rewritten as textual statements capturing their primary data trends and relationships [^48]. This transformation enables large language models (LLMs) to effectively interpret and utilize multi-modal content.

##### Semantic Enhancements.

To improve the quality and coherence of the extracted texts, the FFP pipeline applies the following three key semantic enhancement steps.

1. Redundant chunk de-duplication. We first de-duplicate documents to reduce redundancy, ensuring that duplicate content does not limit the diversity of retrieved information. For any two chunks $s_{i},s_{j}\in\mathcal{C}$ such that $i\neq j$ , we randomly discard $s_{i}$ or $s_{j}$ if the cosine similarity of the dense embeddings of their raw texts $\cos\left(\mathbf{d}_{i},\mathbf{d}_{j}\right)$ exceeds a predefined threshold $\tau_{\text{dedup}}$ .
2. Co-reference resolution. Next, we disambiguate the textual context of each chunk by iteratively resolving co-references. Within each subtitle section, pronouns of entity mentions are replaced with their corresponding antecedents identified from preceding chunks. Specifically, for each chunk containing pronouns, we employ an LLM as a co-reference resolver to perform entity mention replacements. The LLM receives $k$ previous chunks to identify proper antecedents, where $k$ is fixed.
3. Metadata generation. Due to the token-length limitation, document sections may be separated into multiple chunks where content may no longer be self-contained. Thus, we ensure that chunks within a section retain sufficient context from others in the same section for retrieval. We employ an LLM to summarize each section of the financial filing and append the generated summary to the metadata of every chunk obtained from that section. This ensures that each chunk retains enough contextual information while maintaining a minimal context length, enhancing the efficiency and accuracy of document retrieval.

After the aforementioned process, for each chunk $s_{i}$ , dense and sparse embeddings $\mathbf{d}_{i}$ and $\mathbf{p}_{i}$ are generated from $\tilde{t}_{i}$ using a text encoder and BM25, respectively. Furthermore, a dense embedding for the metadata $\mathbf{e}_{i}$ is also generated by a text encoder. The chunk is then represented as a 5-tuple $(\tilde{t}_{i},\tilde{m}_{i},\mathbf{d}_{i},\mathbf{p}_{i},\mathbf{e}_{i})$ . These enhancements ensure that extracted chunks are self-contained, contextually coherent, and semantically enriched, optimizing their utility for downstream processing. Further details regarding the selection of the multi-modal textualization model and the dense embedding model are found in Appendices A.3 and A.4, respectively.

### 3.2. Multi-path Retrieval pipeline

We introduce a Multi-path Retrieval (MPR) pipeline that enhances performance by leveraging both metadata and semantic information during the retrieval process. The pipeline consists of two primary modules: a Query Paraphrasing Module and a Retrieval Module for obtaining relevant answers from diverse sources.

##### Query Paraphrasing Module

An LLM agent is employed to reformulate each input query using FinSage’s specialized vector store, which serves as a comprehensive knowledge base containing all company-related information. This paraphrasing process involves three key steps:

1. Query Decomposition: Each query is segmented into multiple self-contained sub-queries. This ensures that each subquery can be independently addressed by mapping its keywords to the corresponding segments in the knowledge base.
2. Co-reference Resolution: Co-references within each query are resolved by converting the text into standardized English. In this process, all pronouns are replaced with their corresponding antecedents.
3. Context Integration: For queries that reference prior conversation history, relevant contextual information is incorporated to maintain completeness and clarity.

##### Retrieval Module

Traditional retrieval methods typically rely on either sparse or dense retrieval techniques, each presenting challenges when applied to domain-specific tasks. Dense retrievers generally require extensive fine-tuning with substantial resources, whereas sparse retrievers often depend on heuristic rules that can lead to inaccuracies. To address these limitations, we incorporate both metadata-based and hypothesis-based retrieval strategies, resulting in a multi-path retrieval system. Consequently, our MPR pipeline comprises four components:

We collect all results selected by those retrievers into a chunk set, which serves as the output of the retrieval module.

Our metadata retrieval approach is designed to address high-level search tasks, such as question answering that requires reasoning across multiple text segments. Traditional retrieval methods often struggle to capture all relevant chunks; therefore, we incorporate metadata summaries (generated via FFP) under a consistent subtitle to enhance retrieval coherence. Specifically, our approach concatenates each chunk’s heading and summary to form a unified metadata embedding. In our framework, every chunk within a semantic segment is assigned an identical heading-summary representation, ensuring that the retrieval of a single metadata instance inherently retrieves all associated chunks. This design not only reinforces the contextual linkage among chunks from the same document segment but also effectively mitigates retrieval ambiguity when dealing with multiple documents.

The HyDE retriever is designed to further address recall issues. In certain scenarios, target chunks and user queries exhibit only weak correlations, even when the queries are optimally formulated. In such cases, the HyDE retriever leverages Hypothetical Document Embeddings [^49], a specialized query expansion technique which uses an LLM-generated response to the user query as a hypothesis for retrieving similar chunks. To further enhance HyDE’s performance, we augment the LLM’s domain-specific knowledge through instruction fine-tuning on our custom Company dataset, following the InPars method [^8]. Additionally, a smaller model is subsequently trained on a synthesized dataset to emulate the generative capabilities of larger models. As a result, HyDE not only improves the matching accuracy between the generated hypothetical responses and the target chunks but also bolsters overall retrieval performance across diverse content types.

##### Chunk Bundling Module

After retrieval, the MPR pipeline employs a chunk expansion mechanism to enhance contextual coherence among sequential chunks. This approach is particularly critical in financial documents, where key topics and discussions often span multiple chunks or paragraphs. Initially, each chunk is treated as an independent unit. These units are then iteratively expanded by evaluating adjacent chunks (preceding, following, or both) based on a predefined semantic similarity threshold. Formally, for each initial chunk $s_{i}$ , we combine it with adjacent chunks $s_{i-1}$ or $s_{i+1}$ if the cosine similarity of their dense embeddings, namely $\cos(\mathbf{d}_{i},\mathbf{d}_{i-1})$ or $\cos(\mathbf{d}_{i},\mathbf{d}_{i-1})$ ) exceeds an empirically determined threshold $\tau_{\text{exp}}$ .

### 3.3. Document Re-ranking

The Document Re-ranker (DRR) in FinSage acts as an intelligent filter, addressing shortcomings of initial retrieval to enhance accuracy, coherence, and reliability in final generated responses. We employ the BAAI/bge-reranker-v2-Gemma model based on its superior performance in both English and multilingual applications. Within FinSage, the re-ranker refines retrieved documents before passing them to the LLM, providing more relevant contextual input for answer generation. Specifically, the Document Re-ranker scores candidate chunks $s\in\mathcal{R}_{q}$ as $\mathcal{K}\left(s,q\right)$ using a cross-encoder:

$$
\mathcal{K}\left(s_{i},q\right)=\sigma\left(\mathbf{w}^{\top}\text{%
CrossEncoder}\left(\text{concat}\left(q,\tilde{t}_{i}\right)\right)+\beta f%
\left(\tilde{m}_{i}\right)+b\right),
$$

where $\textbf{w}^{\top}\text{CrossEncoder}(\cdot)+b$ is a Transformer-based re-ranker scoring contextual alignment [^15] [^5], and $f\left(\tilde{m}_{i}\right)$ processes metadata to output a scalar bonus, scaled by $\beta$ . The final score is transformed using a sigmoid function $\sigma$ .

##### Time bonus

When ranking chunks for relevance, a common challenge arises when two similar chunks lead to favoring older content instead of the new, potentially more desirable entries. Recognizing that metadata, particularly publication dates, is crucial for evaluating chunk relevance, we incorporate a time bonus for chunk $s_{i}$ , $f\left(\tilde{m}_{i}\right)$ , into the overall ranking score in DRR. Specifically, if the publication date of the chunk is within a year of the query time, there will be an additional bonus. The closer the publication date is to the query time, the larger this bonus will be. This mitigates the issue where the DRR favors older contents over new one when the two chunks have identical embeddings.

##### Direct Preference Optimization

To further enhance ranking performance, we fine-tune the DRR using Direct Preference Optimization (DPO). This method frames preference learning as a binary classification task, where training data consists of preference pairs: a preferred (positive) response $s^{+}$ and a rejected (negative) response $s^{-}$ . The model learns to prioritize high-quality responses by minimizing the cross-entropy loss:

$$
\mathcal{L}{(\text{DPO})}=-\mathbb{E}{(q,s^{+},s^{-})}\left[\log\frac{\mathcal%
{K}(s^{+},q)}{\mathcal{K}(s^{+},q)+\mathcal{K}(s^{-},q)}\right],
$$

ensuring that our re-ranker effectively distinguishes and prioritizes the most relevant document chunks.

The DRR pipeline is iteratively implemented as follows:

1. Retrieval and Annotation: Extensive results are retrieved using FAISS in the Multi-Path Retrieval pipeline (Section 3.2) for a rich set of candidate documents in each query. Retrieved documents are annotated to create preference samples for DPO, distinguishing between relevant and irrelevant matches. The annotated pairs are then organized into a structured dataset with the balance between positive and negative samples maintained to prevent training bias.
2. Evaluation: Multiple evaluation metrics, including Normalized Discounted Cumulative Gain (NDCG) and Mean Reciprocal Rank (MRR) [^34], are employed to verify the model’s ability to determine document relevancy and hence improve DRR’s performance.
3. Model Adjustment: When the model fails to perform on a new test set, the retrieved documents are re-annotated to better represent the underlying patterns and relationships via a careful review and adjustment of training data. The model is retrained on top of the previous version using the updated annotations, refining the ranking ability. This is repeated until a satisfactory performance on the new test set is attained.

After document re-ranking, the RAG pipeline in FinSage follows the traditional method to handle user queries, retrieve related data from the vector database, and generate answers accordingly (Figure 2).

## 4\. Experiments

We conduct experiments across three settings to evaluate FinSage: (1) assessing the Multi-path Retrieval pipeline, (2) evaluating the Document Re-ranker, and (3) measuring overall answer quality.

### 4.1. Datasets and Baseline

To evaluate performance, a manually annotated dataset is typically regarded as the “golden dataset,” with high-quality entries serving as the ground truth [^21]. We utilize two such datasets:

##### FinanceBench

FinanceBench [^16] is a financial question-answering dataset created to evaluate the performance of LLMs on open-book tasks. It includes 150 open-source questions relating to traded companies and provides raw financial documents in PDF format containing straightforward answers. We use 149 questions from FinanceBench and construct a single vector store by processing 83 documents that contain correct answers for these questions with FFP. A fixed length of 256 tokens is adopted when separating semantic segments into chunks. We compare our proposed RAG system with three baseline methods, namely [^16], [^18] and [^37] with their best-matching variants Shared Vector Store, Base256, and Reranker, respectively. These variants generally follow a setup similar to ours, utilizing a single vector store for all filings in FinanceBench, a chunk size of 256 tokens, as well as the retriever before generating answers. The baseline reranker is combined with a cross-encoder reranker which best aligns with our configuration.

##### In-depth Single Company Dataset

Apart from FinanceBench, we construct a custom QA dataset using 12 filings from a single company. These filings are segmented into a vector database, with each chunk fixed at 200 tokens. We manually compile 75 question-answer pairs from SEC 6-K and F-1 filings, associating each question with an average of 8.7 relevant text chunks containing the most pertinent passages. The questions cover various aspects of Lotus Technology Inc., including products, sales data, history, and corporate strategy. To ensure accuracy, we engage domain experts to review the manually annotated chunks, establishing them as the ground truth. The complexity of these questions often necessitates aggregating information from multiple documents or sections, making it challenging to locate answers within a single chunk. We refer to this dataset henceforth as the Company dataset.

### 4.2. Experiment Settings

#### 4.2.1. MPR settings

We present the experiment settings for the Multi-Path Retrieval (MPR) pipeline, following the order of its retrieval workflow. After the query process, FinSage selects the top- $K$ results from the vector database to match the query.

In our HyDE retriever, we train a Qwen‑2.5‑7B‑Instruct to follow the HyDE instructions and acquire finance knowledge from the 72B model. To synthesize the training dataset, we first generate question-document pairs using Qwen-2.5-72B-Instruct and select the top 2,000 pairs based on similarity scores. Two hypothetical chunks are generated for each pair, encapsulating essential domain-specific nuances. After training, the model produces three hypothetical answers for each question during testing, which are then used to retrieve the corresponding set of top- $K$ chunks.

For the metadata retriever, the process selects the top- $K$ metadata entries and includes all chunks from the corresponding semantic segments as candidates. Accordingly, to maintain a consistent number of retrieved chunks across different methods, we adopt varying top‑K values.

Finally, unique chunks are collected across different retrieval methods, after which we select $\tau_{\text{exp}}=0.85$ for the chunk expansion threshold with a limit of $\mathcal{K}=5$ , to include the neighbor chunk with sufficient similarity.

#### 4.2.2. DRR settings

We assess the impact of Document Re-ranker on retrieval effectiveness using different configurations (Top $K$ \+ Different Re-ranker), as detailed in Figure 5. Here, Top $K$ denotes the number of top-reranked chunks by the re-ranker. For re-ranking, we compare our fine-tuned DRR, trained on single-company financial filings, against BAAI/bge-reranker-v2-gemma, a general re-ranker. Our model is fine-tuned using Direct Preference Optimization (DPO) with a contrastive learning objective. The training dataset comprises annotated query-document pairs, each containing one relevant chunk and multiple irrelevant ones. This enables the model to adapt to SEC filings’ terminology and structure, ranking relevant chunks higher for improved retrieval precision. The experiment aims to evaluate whether a domain-specific re-ranker enhances retrieval effectiveness.

#### 4.2.3. Response settings

We evaluate the end-to-end question answering (QA) performance of FinSage by comparing it against question answering approach proposed in [^37] [^18] [^16] on the FinanceBench dataset. Additionally, we conduct QA accuracy evaluation on our in-depth company dataset. For FinanceBench, we construct a single vector store (one store for all filings, chunk size = 256) by processing financial PDF documents using the Financial Filings Preprocessing Pipeline (FFP) and apply our multi-path retriever combined with a fine-tuned document re-ranker to retrieve relevant chunks before generating answers. This setup on FinanceBench resembles the setup of Reranker [^37], Base256 [^18], and Shared Vector Store [^16]. In addition, we conduct a separate end-to-end evaluation on the Company dataset, where we measure QA accuracy by comparing generated answers against ground truth answers. For response generation, we set $K=5$ for each sub-query to efficiently manage LLM token consumption. This threshold is justified by empirical evidence indicating that retrieving five chunks is generally sufficient to generate effective answers [^25].

Table 1. Retrieval Performance on the company dataset. “Avg Num Retrieved” represents the average number of chunks in the retrieved set. Recall, Precision, and F1 scores are calculated based on the relevant chunks retrieved. The bold denotes the best Recall, Precision and F1 produced from FinSage.

<table><tbody><tr><th>Category</th><th>Method</th><td>Avg Recall</td><td>Avg Precision</td><td>Avg F1</td><td>Avg Num Retrieved</td></tr><tr><th rowspan="2">FAISS Retrieval</th><th>FAISS (Baseline)</th><td>0.8194</td><td>0.0941</td><td>0.1646</td><td>75.6</td></tr><tr><th> + Bundle Expansion (Exp)</th><td>0.8103</td><td>0.0999</td><td>0.1733</td><td>70.25</td></tr><tr><th>BM25 Retrieval</th><th> + BM25</th><td>0.8452</td><td>0.1147</td><td>0.1949</td><td>66.24</td></tr><tr><th>Metadata Retrieval</th><th> + Metadata</th><td>0.8573</td><td>0.1198</td><td>0.2037</td><td>64.87</td></tr><tr><th rowspan="3">HyDE Retrieval</th><th> HyDE-1: HyDE(Qwen7B)</th><td>0.8228</td><td>0.1076</td><td>0.1830</td><td>69.09</td></tr><tr><th> HyDE-2: HyDE(Qwen7B-SFT)</th><td>0.8567</td><td>0.1072</td><td>0.1831</td><td>72.92</td></tr><tr><th> HyDE-3: HyDE(Qwen72B)</th><td>0.8323</td><td>0.1078</td><td>0.1844</td><td>69.77</td></tr><tr><th>FinSage</th><th> + BM25+Metadata+HyDE-2 + Exp</th><td>0.9251</td><td>0.1272</td><td>0.2156</td><td>68.75</td></tr></tbody></table>

### 4.3. Evaluation

##### MPR Evaluation

Our MPR pipeline is evaluated using various combinations of retriever paths by analyzing document chunk recommendation metrics (Recall, Precision, F1) on the in-depth dataset. By introducing additional retriever paths, we expect improvements in recall rates due to a more diverse information coverage [^53].

![Refer to caption](https://arxiv.org/html/2504.14493v3/x4.png)

Figure 4. The percentage of relevant chunks selected by retrieval methods relative to the total number of retrieved relevant chunks.

##### DRR Evaluation

We assess the effectiveness of the Document Re-ranker by comparing the retrieved chunks with the manually annotated ground truth dataset. The re-ranker prioritizes and selects up to $K$ chunks per sub-query, where $K$ is an adjustable parameter. We then measure the re-ranking performance with Precision, Normalized Recall, Mean Reciprocal Rank (MRR), and Binary Normalized Discounted Cumulative Gain (nDCG). To ensure a fair assessment, we introduce an adjusted Normalized Recall metric:

$$
\text{Normalized Recall}=\frac{\text{ correctly retrieved chunks}}{\min(\text{%
ground truth chunks},K)}\;.
$$

We cap denominator to $\min(\text{ground truth chunks},K)$ , making it an upper bound for recall calculation. Traditional recall would underestimate and unfairly penalize the model if we were to divide by the actual number of ground truth chunks, despite the reranker functioning optimally within its retrieval limit.

##### Response Evaluation

We compare between the quality of system-generated responses and expert-provided answers through automatic evaluation using GPT-4o. Specifically, we use the CorrectnessEvaluator module from LlamaIndex, which utilizes GPT-4o to systematically score generated responses based on alignment of FinSage’s outputs with ground truth reference answers. This follows prior work [^29] [^30] [^52] which utilize language models to judge the quality of system-generated responses. To complement automatic evaluation, our team manually labeled the responses after careful discussion. Human evaluation focuses on factual correctness, coherence, and completeness, however, minor factual inconsistencies may be tolerated if they do not alter the overall meaning or intent of the response. Details are provided in the appendix. These two metrics together provide a measurement to assess the FinSage’s ability to generate responses that align with the annotated ground truth answers both textually and semantically.

![Refer to caption](https://arxiv.org/html/2504.14493v3/x5.png)

Figure 5. Performance of different re-rankers under different retrieval settings.

## 5\. Results and Analysis

### 5.1. MPR Results

Table 1 demonstrates FinSage’s superior performance through its novel multi-path retrieval architecture. While traditional single-path approaches like FAISS and BM25 show decent performance in isolation, they each capture only limited aspects of the complex financial domain based on superficial semantic matching. FinSage’s innovative combination of multiple specialized retrievers, particularly its integration of metadata-aware retrieval with fine-tuned HyDE hypothetical document generation, allows it to comprehensively capture both the structural and semantic aspects of financial documents. This synergistic approach enables FinSage to maintain high precision while significantly improving recall.

Our experimental results reveal the fine-tuned Qwen2.5-7B-SFT model surpasses a significantly larger Qwen2.5-72B counterpart across key metrics, particularly in recall performance. This highlights the critical role of fine-tuning with high-quality domain-specific data, reinforcing the necessity of FinSage for precise and accurate question-answering in the complex structure of financial filings. The strong performance of our smaller fine-tuned model aligns with emerging research demonstrating that well-adapted smaller language models can match or exceed the performance of larger models in specialized domains [^9], while offering substantial computational efficiency advantages.

To better understand the uniqueness of each retrieval method, we analyze their overlap on the Company dataset. As shown in Figure 4, while each method uniquely contributes to retrieving positive chunks, there is significant overlap, suggesting that hybrid approaches could leverage their combined strengths. Notably, FAISS and HyDE retrieve highly similar positive chunks, with an overlap rate of $52.7\%$ $(15.3\%+12.9\%+15.3\%+9.2\%)$ , compared to their individual recovery rates of $62.9\%$ and $69.6\%$ . This overlap likely arises because HyDE generates hypothetical documents by referencing the original document, preserving much of its context.

### 5.2. DRR Results

We compare re-rankers’ performance in Figure 5, where we compare our trained re-ranker with bge-reranker-v2-Gemma. These results demonstrate that our Document Re-ranker significantly and consistently outperforms the general re-ranker across all settings and metrics in top-5 and top-10 configurations. Notably, our trained re-ranker retrieves more relevant chunks, evidenced by an approximate 15% improvement in recall across all setups. Moreover, performance gains are not limited to retrieving relevant chunks, it also effectively filters out irrelevant information, leading to a substantial precision boost from 5.6% to 18.5%.

It is worth noting that precision, MRR, and binary nDCG all decline as more chunks are extracted by the reranker: precision drops from 78.8% to 38.8%, MRR from 75.4% to 20.7%, and binary nDCG from 85.3% to 53.5%. This consistent trend across benchmark scenarios indicates that extracting additional chunks increases the burden on the re-ranker, resulting in less optimal ranking in chunk selection during re-ranking. Moreover, the rapid degradation in these metrics between Top-10 and Top-15 aligns with previous studies suggesting that retrieving only 5 to 10 chunks is generally sufficient for producing effective answers [^25].

### 5.3. Response Results

Table 2. Performance of End-To-End QA. The bold is from our implementation, which has the top LLM and Manual scores. Results with $*$ are from our experiments, while others are from the original papers.

| Dataset | Method | LLM | Manual |
| --- | --- | --- | --- |
| FinanceBench | [^16] | \- | 0.1900 |
| FinanceBench | [^18] | 0.3262 | 0.3688 |
| FinanceBench | [^37] | 0.2560 | \- |
| FinanceBench | FinSage <sup>∗</sup> | 0.4966 | 0.5705 |
| Company | FinSage <sup>∗</sup> | 0.8533 | 0.8800 |

Table 2 shows performance on the FinanceBench and Company datasets. FinSage achieves a significant improvement over prior methods on FinanceBench, with an LLM accuracy of 49.66%, outperforming [^18] (32.62%) and [^37] (25.60%, aligns most closely with our configuration). Similarly, manual evaluation also reflects an accuracy of 57.05%, substantially higher than the closest competitor [^18] (36.88%). These results indicate that FinSage’s retrieval and ranking mechanisms contribute significantly to improved answer quality. In the Company dataset, FinSage also demonstrates strong performance, which achieves an LLM accuracy of 85.33% and a manual accuracy of 88.00%. The consistently higher scores across both datasets indicate that FinSage is particularly adept at processing structured financial filings with clear contextual information. By retrieving semantically relevant passages across multiple documents, FinSage significantly improves response accuracy, making it highly effective for complex financial question-answering tasks.

Table 3. Response Time Comparison (in seconds)

| Method | Mean | Median | Min | Max |
| --- | --- | --- | --- | --- |
| GraphRAG | 16.90 | 15.27 | 9.86 | 40.67 |
| LightRAG | 12.16 | 8.84 | 3.41 | 859.51 |
| FinSage | 19.34 | 18.57 | 8.57 | 40.02 |

Table 4. Faithful Evaluation Score Comparison

| Method | Questions | Mean | Median | Min | Max | Pass % |
| --- | --- | --- | --- | --- | --- | --- |
| GraphRAG | 71(w/ 4 failures) | 3.46 | 3.50 | 2.0 | 5.0 | 42.50% |
| LightRAG | 75 | 2.45 | 2.00 | 1.0 | 5.0 | 13.67% |
| FinSage | 75 | 4.31 | 5.00 | 1.00 | 5.00 | 82.67% |

### 5.4. Comparison with Other RAG Solutions

We also compare our method with graph-based RAG solutions GraphRAG and LightRAG due to their mainstream usage. Table 3 and 4 shows the advantages of Finsage in terms of response time and performance. This suggests that the additional complexity introduced by graph-based representation does not lead to improved response quality in our experimental context, which emphasizes the importance of balancing response speed with better performance when selecting RAG implementations for specific application domains. Detailed experimental settings and analysis can be found in Appendix F.

## 6\. Conclusion

In this paper, we propose FinSage, a RAG solution for the question-answering task on financial filings. FinSage comprises a multi-modal data pre-processing pipeline, a domain-aware multi-path retrieval system specifically designed for financial data, and a domain-specialized re-ranking module fine-tuned using DPO. Our system demonstrated state-of-the-art performance on expert-curated questions derived from financial filings. Moreover, FinSage has been deployed as a financial question-answering agent in online meetings organized by affiliated entrepreneurs.

## References

Table 5. Retrieval Performance on the Company Dataset with a Fixed top- $K$ . Avg Num Retrieved represents the average number of chunks in the retrieved set. Top‑K is set to 10, so each retriever selects its top 10 results for the retrieval set.

<table><tbody><tr><th>Category</th><th>Method</th><td>Avg Recall</td><td>Avg Precision</td><td>Avg F1</td><td>Avg Num Retrieved</td></tr><tr><th rowspan="2">FAISS Retrieval</th><th>FAISS (Baseline)</th><td>0.5984</td><td>0.4427</td><td>0.4861</td><td>10.8</td></tr><tr><th> + Bundle Expansion(Exp)</th><td>0.6206</td><td>0.4440</td><td>0.4960</td><td>11.28</td></tr><tr><th rowspan="3">HyDE Retrieval</th><th> HyDE-1: HyDE(Qwen7B, w/ Exp)</th><td>0.7019</td><td>0.2119</td><td>0.3084</td><td>28.73</td></tr><tr><th> HyDE-2: HyDE(Qwen7B-SFT, w/ Exp)</th><td>0.7186</td><td>0.2438</td><td>0.3450</td><td>25.48</td></tr><tr><th> HyDE-3: HyDE(Qwen72B, w/ Exp)</th><td>0.7310</td><td>0.2160</td><td>0.3178</td><td>29.49</td></tr><tr><th>FinSage</th><th> + BM25+Metadata+HyDE-2</th><td>0.9251</td><td>0.1272</td><td>0.2156</td><td>68.75</td></tr></tbody></table>

## Appendix A Data Preprocessing Details

To effectively convert PDF files into structured data, we utilize the Mineru tool <sup>1</sup>, which can extract content from PDFs and export it in various formats. The preprocessing workflow is described below.

### A.1. PDF to JSON Conversion Process

We can utilize the Mineru to to process PDF files with the following command:

```
magic-pdf -p {some_pdf} -o {some_output_dir} -m auto
```

Users may need to specify the input PDF file and the output directory. The tool generates the following output files:

- some\_pdf.md: Markdown representation of the PDF content.
- images/: A directory containing extracted images, including tables.
- some\_pdf\_layout.pdf: A visualization of the document’s layout.
- some\_pdf\_middle.json: Intermediate processing results in JSON format.
- some\_pdf\_model.json: Model inference results in JSON format.
- some\_pdf\_origin.pdf: The original PDF file.
- some\_pdf\_spans.pdf: A PDF file showing the bounding box positions at the smallest granularity.
- some\_pdf\_content\_list.json: A structured JSON file representing the document content in reading order.

Among these files, some\_pdf\_content\_list.json stores the document content into blocks, each of which contains the following fields: type, text, text\_level, and page\_idx. The type field differentiates different content types, such as:

\- text: Regular text blocks. - table: Table elements. - img\_path: Image paths referencing extracted tables.

### A.2. Examples of JSON Structure

Text Block Example:

![Refer to caption](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/a2_textblock_1.png)

In this example, type = text \\texttt{type}=\\texttt{text} type = text signifies a text block, while text\_level 1 \\texttt{text\\\_level}=1 text\_level = 1 designates it as a title.

Table Block Example:

![Refer to caption](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/a2_textblock_2.png)

Here, type = table \\texttt{type}=\\texttt{table} type = table denotes a table, with img\_path pointing to the extracted table image.

Image Block Example:

![Refer to caption](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/a2_textblock_3.png)

Here, type = image \\texttt{type}=\\texttt{image} type = image denotes a image, with img\_path pointing to the extracted image.

### A.3. Image Processing and Text Parsing

To extract table information, the Mineru2Base tool leverages the GPT-4o API to convert table images into text. The system iterates through each document block in some\_pdf\_content\_list.json. For blocks containing an img\_path, the tool retrieves the preceding and succeeding blocks as context. The table image is then converted to Base64 format and passed to the GPT-4o API, which generates a structured textual representation.

### A.4. Embedding Model

Two embedding models are used in this project, each serving a distinct purpose: TF-IDF for text deduplication and BGE-M3 for storing text in the database.

For the deduplication task, we employ the TF-IDF tool to convert the text into vector representations. This approach helps to identify and remove redundant text segments by comparing their vector similarities. The model uses term frequency and inverse document frequency to generate vectors, which are then compared using cosine similarity to detect high similarity between text segments. Text with similarities above a predefined threshold is removed, reducing redundancy.

For storing text in the Chroma database, we use the BGE-M3 embedding model. This model, trained on large-scale datasets, transforms text into high-dimensional vectors that capture the semantic meaning of the content. These vectors are then stored in the database, enabling efficient indexing and retrieval for future similarity searches and semantic analysis.

### A.5. Duplicate Removal

To remove redundant content, a de-duplication step is performed using text similarity measurements. The method includes:

1.Chinese word segmentation using the Jieba library. 2.ransforming text into a term-frequency matrix via PyTorch, where the text is vectorized using a TF-IDF approach implemented with torch for efficient matrix computation. 3.Computing cosine similarity between document blocks using PyTorch’s cosine similarity function.

If the similarity score exceeds 0.7 (default threshold), the duplicate block is removed.

### A.6. Coreference Resolution

Coreference resolution is an important task in natural language processing, aiming to identify the entities that pronouns and other referring expressions point to within a text. In simple terms, it analyzes pronouns (such as “he,” “it,” “we,” etc.) and determines the specific object or entity they refer to, making the text more coherent and clear. The relationship between pronouns and their referred entities can significantly affect comprehension, and thus coreference resolution plays a crucial role in improving text readability and reducing ambiguity.

In practical implementation, the algorithm traverses a JSON file containing multiple chunks, each with a title and content field. For each chunk, the coreference resolution follows a specific process: it first searches up to four preceding chunks as references. The search is limited to preceding chunks that share the same title as the current one. If the previous chunk belongs to a different title, it is considered to have low relevance to the current chunk and is thus not considered as a reference.

In this way, the coreference resolution algorithm effectively scans the related content within the text, using the GPT-4o-mini API to resolve pronoun references and replace them with specific entities. This approach not only improves the clarity and coherence of the text but also reduces the ambiguity that pronouns may cause, ensuring the accurate transmission of information.

Detail prompts provided to GPT-4o-mini during the anaphora resolution step are shown in Figure 6:

![Refer to caption](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/prompt_cr.png)

Figure 6. The instruction prompts for anaphora resolution.

### A.7. Title Summarization

Each block receives a summary stored in the title\_summary field. The process involves:

1\. Generating a concise summary for each block. 2. Aggregating summaries to form a higher-level title summary. 3. Storing the final summary in title\_summary.

For example, the original JSON format:

![[Uncaptioned image]](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/a7_textblock_1.png)

\[Uncaptioned image\]

After summarization:

![[Uncaptioned image]](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/a7_textblock_2.png)

\[Uncaptioned image\]

### A.8. Text Segmentation

To maintain manageable block sizes, text segmentation is applied. The segmentation rules are:

\- If a block has fewer than 200 characters, subsequent content is appended until it exceeds 200. - If a block exceeds 200 characters, the last sentence is moved to the next block. - Segmentation is restricted within the same title to prevent cross-title segmentation.

Through this structured preprocessing pipeline, PDF content is efficiently converted into JSON format, ensuring accurate extraction of text, tables, and other elements. This process facilitates subsequent analysis, model applications, and further information retrieval.

### A.9. Loading Chunk into a Vector Database

In this study, text data is loaded into a Chroma-based vector database, using the BGE-M3 embedding model to vectorize the text. The process begins by reading a series of JSON-format files from a specified directory, each containing metadata related to page content and the text itself. Metadata such as page range and publication date are extracted and processed along with the corresponding content. To avoid duplicate data, each piece of text is uniquely identified by calculating its SHA-256 hash, and in case of duplicate content, the system updates the record with the latest version based on the publication date.

Next, the text and associated metadata are stored into the Chroma database in batches. During the storage process, the system also maintains the sequential relationship between documents by adding “previous” and “next” chunk identifiers for texts within the same file. Finally, to further optimize information retrieval, a BM25 index is built based on the text data stored in the Chroma database, improving retrieval efficiency in subsequent searches.

Through this process, we can effectively convert large amounts of text data into vectors and provide efficient database support for future retrieval and analysis.

## Appendix B Reranker Finetune Details

### B.1. Data Preparation

The training data is stored in a JSONL format, where each entry contains the following fields: query, pos, neg, and optionally, pos\_scores, neg\_scores, and prompt. The key fields are as follows:

- query: The query string.
- pos: A list containing one positive candidate related to the query.
- neg: A list containing multiple negative candidates unrelated to the query.
- pos\_scores (optional): A list of scores corresponding to the positive candidates.
- neg\_scores (optional): A list of scores corresponding to the negative candidates.
- prompt (optional): A prompt string used for additional customization of the training data.

The minimal required data format is as follows:

![[Uncaptioned image]](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/b1_textblock_1.png)

\[Uncaptioned image\]

In each labeled sample, the pos field is structured as a list containing only a single positive instance. This positive instance typically represents the most relevant or ideal answer in relation to the query, thereby providing the model with a clear and representative positive reference. In contrast, the neg field consists of a list of multiple negative candidate strings, each reflecting content that is either irrelevant or only weakly related to the query. This data construction facilitates a significant enhancement of the model’s sensitivity and discriminative capability in assessing relevance, achieved through contrastive learning between positive and negative samples during the fine-tuning of the reranker model.

Example of the labeled training data:

![[Uncaptioned image]](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/b1_textblock_2.png)

\[Uncaptioned image\]

![[Uncaptioned image]](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/b1_textblock_3.png)

\[Uncaptioned image\]

The above format is used for fine-tuning a reranker model, where the goal is to reorder the candidate passages based on their relevance to the query.

### B.2. Selection of Positive and Negative Samples

In this study, the selection of positive and negative samples is governed by a systematic and rigorous procedure, meticulously designed to ensure that the chosen samples effectively facilitate both the training and subsequent optimization of the model. The process comprises several carefully orchestrated stages, which are detailed as follows:

Initially, a comprehensive set of questions was curated to represent a wide array of potential query scenarios that the model might encounter in real-world applications. These questions were selected to capture the inherent diversity and complexity of user inquiries, thereby ensuring that the dataset is both representative and robust. For each question, a dual retrieval strategy was implemented using the Faiss and BM25 algorithms within the Chroma vector database. Faiss, renowned for its efficiency in high-dimensional vector similarity search, and BM25, a well-established probabilistic retrieval model, complement each other by capturing both semantic nuances and lexical patterns. This combined approach ensures that each query retrieves a diverse set of candidate answers—typically exceeding twenty per question—thus providing a rich pool of potential responses with varying degrees of relevance and quality.

Subsequent to the retrieval phase, the candidate results underwent an exhaustive manual labeling process. Expert annotators meticulously evaluated each candidate to assess its capacity to accurately and comprehensively address the corresponding question. Candidates that met stringent criteria for precision, relevance, and completeness were designated as positive samples. These positive samples are intended to exemplify the optimal answers, providing a clear and reliable reference for the model during training. Conversely, any candidate that failed to deliver an effective or accurate answer was classified as a negative sample. This deliberate bifurcation into positive and negative samples ensures that the model is exposed to a distinct contrast between high-quality and substandard responses, thereby enhancing its ability to discriminate between relevant and irrelevant content.

To ensure fairness, consistency, and reproducibility throughout the sample selection process, each question was processed using an identical evaluation protocol. Strict adherence to uniform criteria and standardized methods during the manual labeling phase served to minimize potential biases that might otherwise arise from automated selection procedures. This rigorous approach not only guarantees the high quality of both positive and negative samples but also underpins the overall robustness of the training data. Ultimately, this meticulous curation process is instrumental in bolstering the model’s performance, particularly in its capacity to accurately discern and rank relevant content in response to diverse queries.

### B.3. Training Parameters

During the fine-tuning of the reranker model, Low-Rank Adaptation (LoRA) was used to reduce the number of parameters that need to be updated during training, thus enhancing training efficiency. Specifically, LoRA was enabled, with the rank set to 32 and the scaling factor set to 64. The learning rate was set to 1e-4 to ensure stable training and prevent gradient explosion. To save memory and improve stability, the batch size per device was set to 1. Additionally, gradient accumulation was enabled, with gradients updated after processing two batches, allowing for more efficient training while maintaining a small batch size. The model was trained using 10 epochs, and mixed precision training was employed with the bf16 setting to further optimize performance and memory usage.

## Appendix C RAG Evaluation

To evaluate the quality of the Retrieval-Augmented Generation (RAG) model, this study employs two assessment methods: large model evaluation and human evaluation. First, a representative set of questions is collected, covering a range of query scenarios that the model may encounter. For each question, the entire RAG process is executed, including retrieval, generation, and ranking steps, ultimately producing the model’s answers. To facilitate subsequent analysis and evaluation, these generated results are stored in a standardized JSON file format, ensuring traceability and structured data. Through this approach, we can comprehensively assess the performance of the RAG model, evaluating its performance under automated evaluation metrics while also incorporating human review to further analyze the accuracy and relevance of its generated content.

![Refer to caption](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/prompt_llamaindex.png)

Figure 7. Predefined evaluation prompt template used in LlamaIndex’s CorrectnessEvaluator.

### C.1. Environment Setting

Our experiments were conducted on a NVIDIA A100-SXM4-80GB server, where we deploy the Qwen2.5-72B-Instruct-AWQ 4bit model. The model was configured using the following command:

Table 6. Model deployment parameters using VLLM.

| Parameter | value |
| --- | --- |
| max-model-len | 6144 |
| gpu-memoty-utilization | 0.7 |
| engorce-eager | True |
| swap-space | 36 |

### C.2. LLM Evaluation

In this approach, we utilize the open-source tool llamaindex [^24] to systematically evaluate RAG model outputs by loading two JSON files: one containing generated QA pairs from the RAG model, and the other providing reference answers with contextual data in content\_list. Each question is mapped to its reference information, and a Response object is constructed by combining the RAG-generated answer with its concatenated context. We then employ the CorrectnessEvaluator module (backed by a GPT-4o api) to assess each Response, returning a binary passing flag along with detailed feedback.

To facilitate the evaluation, we integrate the correctness assessment module from LlamaIndex’s CorrectnessEvaluator. This module assigns a numerical score (ranging from 1 to 5) to each response based on alignment with reference answers, using a predefined evaluation template. A threshold-based scoring mechanism determines whether a response meets the required correctness level. The evaluator asynchronously processes input queries, system responses, and reference answers using a structured prompt, ensuring consistency and scalability in judgment. The predefined evaluation prompt template encapsulated in the module is as follows:

During the evaluation, logs and statistics are recorded, including total queries processed, successful evaluations, and skipped items, while exceptions are noted and the evaluation continues for remaining data. Finally, the results—comprising the question, generated answer, reference answer, evaluation status, and feedback—are stored in a structured JSON file for further analysis, providing a robust, LLM-driven metric for measuring and tracing the fidelity of RAG-generated responses.

An example of the result is as below:

![Refer to caption](https://arxiv.org/html/2504.14493v3/extracted/6518019/appendix/llm_result_json.png)

Figure 8. Example question answering results

### C.3. Re-ranker Evaluation

Binary Normalized Discounted Cumulative Gain (BnDCG) measures ranking quality by applying position-aware discounting with logarithmic scaling. Since our manually annotated dataset lacks explicit ranking scores for ground truth chunks, we adopt a binary relevance model (1 for relevant, 0 for irrelevant). DCG and its ideal counterpart (IDCG) are computed as:

$$
\text{DCG}=\sum_{i=1}^{n}\frac{rel_{i}}{\log_{2}(i+1)}
$$

where $rel_{i}$ is the binary relevance score of the retrieved chunk at position $i$ , taking values of either 1 (relevant) or 0 (irrelevant).

The Ideal DCG (IDCG) is computed by sorting all relevant chunks to the top positions:

$$
\text{IDCG}=\sum_{i=1}^{n^{*}}\frac{1}{\log_{2}(i+1)}
$$

where $n^{*}$ is the total number of relevant chunks in the dataset, and $rel_{i}=1$ for all positions $i$ in the ideal ranking, ensuring that all relevant chunks appear first. Finally, BnDCG is given by:

$$
\text{BnDCG}=\frac{\text{DCG}}{\text{IDCG}}
$$

ensuring a normalized ranking score between 0 and 1, where 1 represents a perfect ranking.

Table 7. Performance comparison of different re-rankers under different retrieval settings.

<table><tbody><tr><th>Method</th><td>Precision</td><td>Normalized Recall</td><td>MRR</td><td>Binary nDCG</td></tr><tr><th colspan="5">5 Candidate Results per Retriever (R=5):</th></tr><tr><th>Top-5 BGE</th><td>0.5913</td><td>0.6043</td><td>0.6570</td><td>0.7540</td></tr><tr><th>Top-5 trained Reranker</th><td>0.7324</td><td>0.7456</td><td>0.7078</td><td>0.8124</td></tr><tr><th>Top-10 BGE</th><td>0.3771</td><td>0.6881</td><td>0.3854</td><td>0.6011</td></tr><tr><th>Top-10 trained Reranker</th><td>0.4424</td><td>0.7783</td><td>0.3338</td><td>0.6097</td></tr><tr><th colspan="5">10 Candidate Results per Retriever (R=10):</th></tr><tr><th>Top-5 BGE</th><td>0.6028</td><td>0.6130</td><td>0.6540</td><td>0.7638</td></tr><tr><th>Top-5 trained Reranker</th><td>0.7878</td><td>0.7910</td><td>0.7545</td><td>0.8533</td></tr><tr><th>Top-10 BGE</th><td>0.4133</td><td>0.5985</td><td>0.4533</td><td>0.6285</td></tr><tr><th>Top-10 trained Reranker</th><td>0.5657</td><td>0.8196</td><td>0.5155</td><td>0.6958</td></tr><tr><th>Top-15 BGE</th><td>0.3318</td><td>0.6889</td><td>0.3974</td><td>0.5680</td></tr><tr><th>Top-15 trained Reranker</th><td>0.3883</td><td>0.8064</td><td>0.2071</td><td>0.5354</td></tr></tbody></table>

![Refer to caption](https://arxiv.org/html/2504.14493v3/x6.png)

Figure 9. Performance comparison of different re-rankers under different retrieval settings when limiting the retrieval bundle to 5.

## Appendix D Efficiency and cost analysis

Table 8. System Efficiency and Deployment Cost

| Step | Process | Time (s) | Model Used | Token Usage | Cost Estimation |
| --- | --- | --- | --- | --- | --- |
| 1 | Query rewriting | $\sim$ 2.5 | GPT-4o | $\sim$ 1200 | $\sim$ $0.005 |
| 2 | HyDE per sub-query (async) | $\sim$ 4.2 | GPT-4o | $\sim$ 500 | $\sim$ $0.002 $\times$ $n$ |
| 3 | Retrieval & reranking | $\sim$ 4.7 | Local | N/A | 24GB GPU |
| 4 | Sub-query answering (async) | $\sim$ 4.7 | GPT-4o | $\sim$ 2500 | $\sim$ $0.012 $\times$ $n$ |
| 5 | Final answer merging | $\sim$ 1.7 | GPT-4o | $\sim$ 200 + 200 $\times$ $n$ | $\sim$ $0.002 + $0.002 $\times$ $n$ |
| Total | — | $\sim$ 13–17 | — | $\sim$ 3.7k + 3k $\times$ $n$ | $\sim$ $0.017 + $0.016 $\times$ $n$ |

$n$ denotes the number of sub-queries.

Table 9. Retrieval Latency.

| Method | Avg Time (s) |
| --- | --- |
| FAISS | 0.057 |
| Metadata(FAISS) | 0.050 |
| BM25 | 0.014 |
| Total | 0.121 |

To evaluate computational efficiency, we conducted detailed benchmarks using an NVIDIA H20 GPU. This hardware surpasses the minimum system requirement of a GPU with 24GB of memory, making it available to increase the batch size for the re-ranker model, resulting in higher inference throughput. Table 8 summarizes key performance metrics, specifically the latency and estimated cost per user request. Latency is defined as the time elapsed from receiving a user request to generating the first token of the final response. Our analysis indicates that the primary computational costs originate from two main sources: the LLM inference steps, where latency scales with the length of the generated output, and the re-ranker model inference. And the estimated average cost to process a request involving a single sub-query is approximately 13 seconds with $0.03. Furthermore, Table 9 details the retrieval latency for the In-depth company dataset, demonstrating the efficiency of our multi-path retriever implementation.

## Appendix E End-user feedback analysis

Our system is actively used by a major industrial client, CG Matrix Technology Limited, where FinSage has processed 2,702 user queries with a strong average satisfaction score of 4.19/5.0. The satisfaction score is the rating users give to each response generated by FinSage, with scores ranging from 1-5 (including half-point ratings like 4.5). Overall score distribution in table 10 reveals that 81.87% of all queries received a score of between 4 and 5, whcih indicates high end-user satisfaction with FinSage’s responses.

As shown in table 11, we also categorized the questions into RAG questions (91.9%) and Non-RAG questions (8.1%). The distribution indicates that the predominant use of the system focuses on retrieving domain-specific financial information, which aligns with our intended design goals. The difference of average satisfaction score between RAG (4.13/5.0) and Non-RAG questions (4.80/5.0) derives from the inherent complexity of financial queries requiring precise retrieved context versus more general knowledge questions that LLM that already acquired.

For RAG questions, we categorize them into 4 categories, each addressing distinct informational needs in the financial domain as shown in table 12:

- Business, Products, Competition (35.2%): This category encompasses queries about product lines, pricing strategies, sales channels, market positioning, and competitive advantages. Users frequently inquire about specific product offerings, international market presence, competitive landscape analysis, research and development investments, and strategic business advantages. These questions require the system to synthesize information across product specifications, market analysis documents, and competitive intelligence reports.
- Basic Information, Equity Structure (28.3%): Questions in this category focus on fundamental company information, stock data, shareholder composition, management profiles, and corporate governance details. Users seek information about headquarters location, stock exchange listings, major shareholders, board composition, and corporate relationships. Answering these queries requires precise extraction of factual data points from corporate filings, annual reports, and governance documents.
- Financial Status, Performance (25.8%): This category contains queries about financial metrics, operational performance, profitability measures, and forward-looking projections. Users typically request specific financial indicators such as gross margins, operational profits/losses, delivery volumes, sales forecasts, and financial ratios. These questions often involve temporal reasoning and numerical analysis across multiple financial statements and reports.
- Regulatory Policy (2.5%): The smallest but highly specialized category addresses regulatory frameworks, tariff structures, geopolitical influences, and policy impacts. Users inquire about tariff applications, subsidy programs, tax incentives, and regulatory compliance requirements. These complex queries require the system to interpret regulatory documents and assess their implications on business operations.

While examining specific RAG question categories (table 12), we notice Business, Products, Competition queries were most frequent (35.2%) with medium average satisfication score, while for Regulatory, Policy questions, even it represents only 2.5% of total queries, it receives relatively high satisfaction scores (4.40/5.0), which demonstrates FinSage’s effectiveness in handling complex compliance-related inquiries. However, Financial status, Performance queries receive the lowest average satisfaction score (3.88/5.0) among RAG categories, this suggests the area for potential improvement, which requires more precise numerical data retrieval and temporal reasoning across multiple chunks that FinSage might have to incoporate.

Table 10. Detailed Score Distribution

| Score | Count | Percentage |
| --- | --- | --- |
| 1.0 | 100 | 3.70% |
| 2.0 | 76 | 2.81% |
| 2.5 | 33 | 1.22% |
| 3.0 | 206 | 7.62% |
| 3.5 | 75 | 2.78% |
| 4.0 | 227 | 8.40% |
| 4.5 | 1466 | 54.26% |
| 5.0 | 519 | 19.21% |

Table 11. Distribution and Performance of RAG vs Non-RAG Questions

| Question Type | Count | Percentage | Avg. Score |
| --- | --- | --- | --- |
| RAG questions | 2,482 | 91.9% | 4.13/5.0 |
| Non-RAG questions | 220 | 8.1% | 4.80/5.0 |

Table 12. Distribution and Performance of user feedback by RAG Question Category. Percentages shown are relative to all RAG questions, which constitute a subset of total questions in the user queries.

| RAG Question Category | Count | Percentage | Avg. Score |
| --- | --- | --- | --- |
| business\_products\_competition | 952 | 38.4% | 4.23/5.0 |
| basic\_info\_equity\_structure | 765 | 30.8% | 4.22/5.0 |
| financial\_status\_Performance | 697 | 28.1% | 3.88/5.0 |
| regulatory\_policy | 68 | 2.7% | 4.40/5.0 |

## Appendix F Alternative Methodology comparison

We also explore the usage of graph-based representations, we conducte additional experiments with GraphRAG and LightRAG due to their mainstream usage for graph-based retrieval, showing unsatisfactory performance from both graph-based retrieval models (Table 3 and 4).

### F.1. GraphRAG Configuration

GraphRAG is a graph-based retrieval system that uses knowledge graph representations to enhance contextual understanding. The configuration is detailed in Table 13.

Table 13. GraphRAG Configuration Parameters and Methods

<table><tbody><tr><td>Parameter / Method</td><td>Value / Description</td></tr><tr><td colspan="2">Chat Model</td></tr><tr><td>Model</td><td>gpt-4o</td></tr><tr><td>Concurrent Requests</td><td>25</td></tr><tr><td>Async Mode</td><td>threaded</td></tr><tr><td colspan="2">Embedding Model</td></tr><tr><td>Model</td><td>text-embedding-3-small</td></tr><tr><td>Concurrent Requests</td><td>25</td></tr><tr><td colspan="2">Data Processing</td></tr><tr><td>Chunk Size</td><td>1200</td></tr><tr><td>Chunk Overlap</td><td>100</td></tr><tr><td>Group By</td><td>id</td></tr><tr><td>Vector Store</td><td>lancedb</td></tr><tr><td colspan="2">Graph Processing</td></tr><tr><td>Entity Types</td><td>organization, person, geo, event</td></tr><tr><td>Extract Claims</td><td>disabled (optional)</td></tr><tr><td>Max Cluster Size</td><td>10</td></tr><tr><td>Summary Max Length</td><td>500</td></tr><tr><td colspan="2">Query Methods</td></tr><tr><td>local_search</td><td>Context-dependent information</td></tr><tr><td>global_search</td><td>Map-reduce approach</td></tr><tr><td>drift_search</td><td>Handles concept drift</td></tr><tr><td>basic_search</td><td>Simple retrieval mechanism</td></tr></tbody></table>

### F.2. LightRAG Configuration

LightRAG represents a more streamlined approach which prioritizes efficiency while maintaining retrieval quality. The detailed configuration is shown in Table 14.

Table 14. LightRAG Configuration Parameters

<table><tbody><tr><td>Parameter</td><td>Value / Description</td></tr><tr><td colspan="2">Language Model</td></tr><tr><td>Model</td><td>GPT-4o</td></tr><tr><td>Configuration</td><td>custom_llm_model_func</td></tr><tr><td colspan="2">Embedding Model</td></tr><tr><td>Model</td><td>text-embedding-3-small</td></tr><tr><td>Dimension</td><td>1536 (auto-detected)</td></tr><tr><td>Max Token Size</td><td>8192</td></tr><tr><td colspan="2">Parallel Processing</td></tr><tr><td>embedding_batch_num</td><td>128</td></tr><tr><td>embedding_func_max_async</td><td>64</td></tr><tr><td>max_parallel_insert</td><td>8</td></tr><tr><td>llm_model_max_async</td><td>16</td></tr><tr><td>insert_batch_size</td><td>32</td></tr><tr><td colspan="2">查询参数 - 检索模式</td></tr><tr><td>模式</td><td>Mix（默认）、本地、全局、混合、天真</td></tr><tr><td>top_k</td><td>60（默认，可配置）</td></tr><tr><td colspan="2">查询参数 - 令牌限制</td></tr><tr><td>max_token_for_text_unit</td><td>4000</td></tr><tr><td>max_token_for_global_context</td><td>4000</td></tr><tr><td>max_token_for_local_context</td><td>4000</td></tr><tr><td colspan="2">响应控制</td></tr><tr><td>response_type</td><td>“多段”</td></tr><tr><td>溪流</td><td>错误</td></tr><tr><td>only_need_context</td><td>错误</td></tr><tr><td>only_need_prompt</td><td>错误</td></tr><tr><td colspan="2">关键词参数</td></tr><tr><td>hl_keywords</td><td>高层关键词：检索优先级</td></tr><tr><td>ll_keywords</td><td>低层关键词：精炼</td></tr></tbody></table>

### F.3。比较分析

我们在表3和表4中展示的实验结果揭示了GraphRAG与LightRAG实现之间性能权衡与FinSage相比的重要见解。

虽然两种检索模型都通过结构关系实现了更强的上下文理解，但我们注意到它们在多个关键指标上的表现不尽如人意。GraphRAG 获得了中等的忠实评估评分（平均：3.46），通过率为42.50%，但代价是响应时间更长（平均：16.09秒）。LightRAG 优化了速度（平均：12.16秒），但忠实评价表现最差，仅有13.67%的通过率，这在金融问答领域中不可接受。总体而言，FinSage 展现出优异的忠实评估分数（平均：4.31），通过率为82.67%，尽管响应时间稍长（平均：19.34秒）。这表明基于图的表示带来的额外复杂性在我们的实验环境中并未转化为响应质量的提升。这些发现强调了在为特定应用领域选择RAG实现时，平衡响应速度与响应质量的重要性。

## 附录G附加结果

### G.1。重新排名结果

我们还评估了文档重新排序器对检索效果的影响，采用多种方法。 $R$ 详见表7。 $R$ 表示每个检索者的候选组合数量。该评估下的检索系统整合了四个检索器——FAISS（基线）、BM25、元数据和HyDE——至少检索 $4\times R$ 块状。同时增加 $R$ 这不仅增加了检索相关区块的几率，也加剧了重排序者过滤无关区块的挑战。

[^1]: 

[^2]: Garima Agrawal, Tharindu Kumarage, Zeyad Alghamdi, and Huan Liu. 2024. Mindful-RAG: A Study of Points of Failure in Retrieval Augmented Generation. arXiv:2407.12216 \[cs.IR\] [https://arxiv.org/abs/2407.12216](https://arxiv.org/abs/2407.12216)

[^3]: Anonymous. 2024. TabMeta: Table Metadata Generation with LLM-Curated Dataset and LLM-Judges. In *Submitted to ACL Rolling Review - June 2024*. [https://openreview.net/forum?id=NXYVm3AjG2](https://openreview.net/forum?id=NXYVm3AjG2) under review.

[^4]: Akari Asai, Zeqiu Wu, Yizhong Wang, Avirup Sil, and Hannaneh Hajishirzi. 2024. Self-RAG: Learning to retrieve, generate, and critique through self-reflection. In *Proceedings of the Twelfth International Conference on Learning Representations*.

[^5]: Arian Askari, Amin Abolghasemi, Gabriella Pasi, Wessel Kraaij, and Suzan Verberne. 2023. Injecting the BM25 Score as Text Improves BERT-Based Re-rankers. arXiv:2301.09728 \[cs.IR\] [https://arxiv.org/abs/2301.09728](https://arxiv.org/abs/2301.09728)

[^6]: Scott Barnett, Stefanus Kurniawan, Srikanth Thudumu, Zach Brannelly, and Mohamed Abdelrazek. 2024. Seven Failure Points When Engineering a Retrieval Augmented Generation System. arXiv:2401.05856 \[cs.SE\] [https://arxiv.org/abs/2401.05856](https://arxiv.org/abs/2401.05856)

[^7]: Maciej Besta, Ales Kubicek, Roman Niggli, Robert Gerstenberger, Lucas Weitzendorf, Mingyuan Chi, Patrick Iff, Joanna Gajda, Piotr Nyczyk, Jürgen Müller, Hubert Niewiadomski, Marcin Chrapek, Michał Podstawski, and Torsten Hoefler. 2024. Multi-Head RAG: Solving Multi-Aspect Problems with LLMs. arXiv:2406.05085 \[cs.CL\] [https://arxiv.org/abs/2406.05085](https://arxiv.org/abs/2406.05085)

[^8]: Luiz Bonifacio, Hugo Abonizio, Marzieh Fadaee, and Rodrigo Nogueira. 2022. InPars: Unsupervised Dataset Generation for Information Retrieval. In *Proceedings of the 45th International ACM SIGIR Conference on Research and Development in Information Retrieval* (Madrid, Spain) *(SIGIR ’22)*. Association for Computing Machinery, New York, NY, USA, 2387–2392. [doi:10.1145/3477495.3531863](https://doi.org/10.1145/3477495.3531863)

[^9]: Martin Juan José Bucher and Marco Martini. 2024. Fine-Tuned ’Small’ LLMs (Still) Significantly Outperform Zero-Shot Generative AI Models in Text Classification. arXiv:2406.08660 \[cs.CL\] [https://arxiv.org/abs/2406.08660](https://arxiv.org/abs/2406.08660)

[^10]: Deng Cai, Yan Wang, Lemao Liu, and Shuming Shi. 2022. Recent Advances in Retrieval-Augmented Text Generation. In *Proceedings of the 45th International ACM SIGIR Conference on Research and Development in Information Retrieval* (Madrid, Spain) *(SIGIR ’22)*. Association for Computing Machinery, New York, NY, USA, 3417–3419. [doi:10.1145/3477495.3532682](https://doi.org/10.1145/3477495.3532682)

[^11]: Jianlv Chen, Shitao Xiao, Peitian Zhang, Kun Luo, Defu Lian, and Zheng Liu. 2024. Bge m3-embedding: Multi-lingual, multi-functionality, multi-granularity text embeddings through self-knowledge distillation. *arXiv preprint arXiv:2402.03216* (2024).

[^12]: Wenhu Chen, Hexiang Hu, Xi Chen, Pat Verga, and William Cohen. 2022. MuRAG: Multimodal Retrieval-Augmented Generator for Open Question Answering over Images and Text. In *Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing*, Yoav Goldberg, Zornitsa Kozareva, and Yue Zhang (Eds.). Association for Computational Linguistics, Abu Dhabi, United Arab Emirates, 5558–5570. [doi:10.18653/v1/2022.emnlp-main.375](https://doi.org/10.18653/v1/2022.emnlp-main.375)

[^13]: MinerU Contributors. 2024. MinerU: A One-stop, Open-source, High-quality Data Extraction Tool. [https://github.com/opendatalab/MinerU](https://github.com/opendatalab/MinerU).

[^14]: Gabriel de Souza P. Moreira, Ronay Ak, Benedikt Schifferer, Mengyao Xu, Radek Osmulski, and Even Oldridge. 2024. Enhancing Q&A Text Retrieval with Ranking Models: Benchmarking, fine-tuning and deploying Rerankers for RAG. arXiv:2409.07691 \[cs.IR\] [https://arxiv.org/abs/2409.07691](https://arxiv.org/abs/2409.07691)

[^15]: Hervé Déjean, Stéphane Clinchant, and Thibault Formal. 2024. A Thorough Comparison of Cross-Encoders and LLMs for Reranking SPLADE. arXiv:2403.10407 \[cs.IR\] [https://arxiv.org/abs/2403.10407](https://arxiv.org/abs/2403.10407)

[^16]: Pranab Islam, Anand Kannappan, Douwe Kiela, Rebecca Qian, Nino Scherrer, and Bertie Vidgen. 2023. FinanceBench: A New Benchmark for Financial Question Answering. arXiv:2311.11944 \[cs.CL\]

[^17]: Mathew Jacob, Erik Lindgren, Matei Zaharia, Michael Carbin, Omar Khattab, and Andrew Drozdov. 2024. Drowning in Documents: Consequences of Scaling Reranker Inference. arXiv:2411.11767 \[cs.IR\] [https://arxiv.org/abs/2411.11767](https://arxiv.org/abs/2411.11767)

[^18]: Antonio Jimeno-Yepes, Yao You, Jan Milczek, Sebastian Laverde, and Renyu Li. 2024. Financial Report Chunking for Effective Retrieval Augmented Generation. *ArXiv* abs/2402.05131 (2024). [https://api.semanticscholar.org/CorpusID:267547721](https://api.semanticscholar.org/CorpusID:267547721)

[^19]: Jeff Johnson, Matthijs Douze, and Hervé Jégou. 2019. Billion-scale similarity search with GPUs. *IEEE Transactions on Big Data* 7, 3 (2019), 535–547.

[^20]: Vladimir Karpukhin, Barlas Oguz, Sewon Min, Patrick Lewis, Ledell Wu, Sergey Edunov, Danqi Chen, and Wen-tau Yih. 2020. Dense Passage Retrieval for Open-Domain Question Answering. In *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)*. 6769–6781.

[^21]: klu.ai. \[n. d.\]. klu.ai. [https://docs.klu.ai/](https://docs.klu.ai/)

[^22]: Muzhi Li, Minda Hu, Irwin King, and Ho-fung Leung. 2024a. The Integration of Semantic and Structural Knowledge in Knowledge Graph Entity Typing. In *Proceedings of the 2024 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (Volume 1: Long Papers)*, Kevin Duh, Helena Gomez, and Steven Bethard (Eds.). Association for Computational Linguistics, Mexico City, Mexico, 6625–6638. [doi:10.18653/v1/2024.naacl-long.369](https://doi.org/10.18653/v1/2024.naacl-long.369)

[^23]: Xiaoxi Li, Jiajie Jin, Yujia Zhou, Yuyao Zhang, Peitian Zhang, Yutao Zhu, and Zhicheng Dou. 2024b. From Matching to Generation: A Survey on Generative Information Retrieval. arXiv:2404.14851 \[cs.IR\] [https://arxiv.org/abs/2404.14851](https://arxiv.org/abs/2404.14851)

[^24]: Jerry Liu. 2022. *LlamaIndex*. [doi:10.5281/zenodo.1234](https://doi.org/10.5281/zenodo.1234)

[^25]: Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, and Percy Liang. 2023. Lost in the Middle: How Language Models Use Long Contexts. arXiv:2307.03172 \[cs.CL\] [https://arxiv.org/abs/2307.03172](https://arxiv.org/abs/2307.03172)

[^26]: Yanming Liu, Xinyue Peng, Xuhong Zhang, Weihao Liu, Jianwei Yin, Jiannan Cao, and Tianyu Du. 2024. RA-ISF: Learning to answer and understand from retrieval augmentation via iterative self-feedback. *arXiv preprint arXiv:2403.06840* (2024).

[^27]: Xinwei Long, Jiali Zeng, Fandong Meng, Zhiyuan Ma, Kaiyan Zhang, Bowen Zhou, and Jie Zhou. 2024. Generative multi-modal knowledge retrieval with large language models. In *Proceedings of the Thirty-Eighth AAAI Conference on Artificial Intelligence and Thirty-Sixth Conference on Innovative Applications of Artificial Intelligence and Fourteenth Symposium on Educational Advances in Artificial Intelligence* *(AAAI’24/IAAI’24/EAAI’24)*. AAAI Press, Article 2089, 9 pages. [doi:10.1609/aaai.v38i17.29837](https://doi.org/10.1609/aaai.v38i17.29837)

[^28]: Shengjie Ma, Chengjin Xu, Xuhui Jiang, Muzhi Li, Huaren Qu, Cehao Yang, Jiaxin Mao, and Jian Guo. 2025. Think-on-Graph 2.0: Deep and Faithful Large Language Model Reasoning with Knowledge-guided Retrieval Augmented Generation. In *The Thirteenth International Conference on Learning Representations*. [https://openreview.net/forum?id=oFBu7qaZpS](https://openreview.net/forum?id=oFBu7qaZpS)

[^29]: Steven Moore, Huy Anh Nguyen, Tianying Chen, and John C. Stamper. 2023. Assessing the Quality of Multiple-Choice Questions Using GPT-4 and Rule-Based Methods. *CoRR* abs/2307.08161 (2023). [doi:10.48550/ARXIV.2307.08161](https://doi.org/10.48550/ARXIV.2307.08161) arXiv:2307.08161

[^30]: Ben Naismith, Phoebe Mulcaire, and Jill Burstein. 2023. Automated evaluation of written discourse coherence using GPT-4. In *Proceedings of the 18th Workshop on Innovative Use of NLP for Building Educational Applications (BEA 2023)*, Ekaterina Kochmar, Jill Burstein, Andrea Horbach, Ronja Laarmann-Quante, Nitin Madnani, Anaïs Tack, Victoria Yaneva, Zheng Yuan, and Torsten Zesch (Eds.). Association for Computational Linguistics, Toronto, Canada, 394–403. [doi:10.18653/v1/2023.bea-1.32](https://doi.org/10.18653/v1/2023.bea-1.32)

[^31]: Shashank Rajput, Nikhil Mehta, Anima Singh, Raghunandan H. Keshavan, Trung Vu, Lukasz Heldt, Lichan Hong, Yi Tay, Vinh Q. Tran, Jonah Samost, Maciej Kula, Ed H. Chi, and Maheswaran Sathiamoorthy. 2023. Recommender Systems with Generative Retrieval. arXiv:2305.05065 \[cs.IR\] [https://arxiv.org/abs/2305.05065](https://arxiv.org/abs/2305.05065)

[^32]: Monica Riedler and Stefan Langer. 2024. Beyond Text: Optimizing RAG with Multimodal Inputs for Industrial Applications. arXiv:2410.21943 \[cs.CL\] [https://arxiv.org/abs/2410.21943](https://arxiv.org/abs/2410.21943)

[^33]: Stephen Robertson, Hugo Zaragoza, et al. 2009. The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends® in Information Retrieval* 3, 4 (2009), 333–389.

[^34]: Idan Schwartz. 2021. Ensemble of MRR and NDCG models for Visual Dialog. arXiv:2104.07511 \[cs.AI\] [https://arxiv.org/abs/2104.07511](https://arxiv.org/abs/2104.07511)

[^35]: SEC. 2024a. JP Morgan Affiliates to Pay 151 Million to Resolve SEC Enforcement Actions. [https://www.sec.gov/newsroom/press-releases/2024-178](https://www.sec.gov/newsroom/press-releases/2024-178)

[^36]: SEC. 2024b. SEC Levies More Than 3.8 Million in Penalties in Sweep of Late Beneficial Ownership and Insider Transaction Reports. [https://www.sec.gov/newsroom/press-releases/2024-148](https://www.sec.gov/newsroom/press-releases/2024-148)

[^37]: Spurthi Setty, Harsh Thakkar, Alyssa Lee, Eden Chung, and Natan Vidra. 2024. Improving Retrieval for RAG based Question Answering Models on Financial Documents. arXiv:2404.07221 \[cs.IR\] [https://arxiv.org/abs/2404.07221](https://arxiv.org/abs/2404.07221)

[^38]: Shalin Shah, Srikanth Ryali, and Ramasubbu Venkatesh. 2024. Multi-Document Financial Question Answering using LLMs. arXiv:2411.07264 \[cs.IR\] [https://arxiv.org/abs/2411.07264](https://arxiv.org/abs/2411.07264)

[^39]: Dewang Sultania, Zhaoyu Lu, Twisha Naik, Franck Dernoncourt, David Seunghyun Yoon, Sanat Sharma, Trung Bui, Ashok Gupta, Tushar Vatsa, Suhas Suresha, Ishita Verma, Vibha Belavadi, Cheng Chen, and Michael Friedrich. 2024. Domain-specific Question Answering with Hybrid Search. arXiv:2412.03736 \[cs.CL\] [https://arxiv.org/abs/2412.03736](https://arxiv.org/abs/2412.03736)

[^40]: C. Wang, Q. Long, M. Xiao, et al. 2024. Biorag: A RAG-LLM framework for biological question reasoning. *arXiv preprint arXiv:2408.01107* (2024).

[^41]: Yile Wang, Peng Li, Maosong Sun, and Yang Liu. 2023. Self-knowledge guided retrieval augmentation for large language models. In *Findings of the Association for Computational Linguistics: EMNLP 2023*. 10303–10315.

[^42]: Peng Xia, Kangyu Zhu, Haoran Li, Tianze Wang, Weijia Shi, Sheng Wang, Linjun Zhang, James Zou, and Huaxiu Yao. 2024. MMed-RAG: Versatile Multimodal RAG System for Medical Vision Language Models. arXiv:2410.13085 \[cs.LG\] [https://arxiv.org/abs/2410.13085](https://arxiv.org/abs/2410.13085)

[^43]: Qianqian Xie, Dong Li, Mengxi Xiao, Zihao Jiang, Ruoyu Xiang, Xiao Zhang, Zhengyu Chen, Yueru He, Weiguang Han, Yuzhe Yang, Shunian Chen, Yifei Zhang, Lihang Shen, Daniel Kim, Zhiwei Liu, Zheheng Luo, Yangyang Yu, Yupeng Cao, Zhiyang Deng, Zhiyuan Yao, Haohang Li, Duanyu Feng, Yongfu Dai, VijayaSai Somasundaram, Peng Lu, Yilun Zhao, Yitao Long, Guojun Xiong, Kaleb Smith, Honghai Yu, Yanzhao Lai, Min Peng, Jianyun Nie, Jordan W. Suchow, Xiao-Yang Liu, Benyou Wang, Alejandro Lopez-Lira, Jimin Huang, and Sophia Ananiadou. 2024. Open-FinLLMs: Open Multimodal Large Language Models for Financial Applications. arXiv:2408.11878 \[cs.CL\] [https://arxiv.org/abs/2408.11878](https://arxiv.org/abs/2408.11878)

[^44]: Lee Xiong, Chenyan Xiong, Ye Li, Kwok-Fung Tang, Jialin Liu, Paul Bennett, Junaid Ahmed, and Arnold Overwijk. 2020. Approximate nearest neighbor negative contrastive learning for dense text retrieval. *arXiv preprint arXiv:2007.00808* (2020).

[^45]: Shi Yu, Chaoyue Tang, Bokai Xu, Junbo Cui, Junhao Ran, Yukun Yan, Zhenghao Liu, Shuo Wang, Xu Han, Zhiyuan Liu, and Maosong Sun. 2025. VisRAG: Vision-based Retrieval-augmented Generation on Multi-modality Documents. In *The Thirteenth International Conference on Learning Representations*. [https://openreview.net/forum?id=zG459X3Xge](https://openreview.net/forum?id=zG459X3Xge)

[^46]: Ye Yuan, Chengwu Liu, Jingyang Yuan, Gongbo Sun, Siqi Li, and Ming Zhang. 2024. A Hybrid RAG System with Comprehensive Enhancement on Complex Reasoning. arXiv:2408.05141 \[cs.CL\] [https://arxiv.org/abs/2408.05141](https://arxiv.org/abs/2408.05141)

[^47]: Wenjia Zhai. 2024. Self-adaptive Multimodal Retrieval-Augmented Generation. arXiv:2410.11321 \[cs.CL\] [https://arxiv.org/abs/2410.11321](https://arxiv.org/abs/2410.11321)

[^48]: Le Zhang, Yihong Wu, Fengran Mo, Jian-Yun Nie, and Aishwarya Agrawal. 2023. MoqaGPT: Zero-Shot Multi-modal Open-domain Question Answering with Large Language Model. *arXiv preprint arXiv:2310.13265* (2023).

[^49]: Le Zhang, Yihong Wu, Qian Yang, and Jian-Yun Nie. 2024b. Exploring the Best Practices of Query Expansion with Large Language Models. In *Findings of the Association for Computational Linguistics: EMNLP 2024*. 1872–1883.

[^50]: Shengyu Zhang, Linfeng Dong, Xiaoya Li, Sen Zhang, Xiaofei Sun, Shuhe Wang, Jiwei Li, Runyi Hu, Tianwei Zhang, Fei Wu, and Guoyin Wang. 2024a. Instruction Tuning for Large Language Models: A Survey. arXiv:2308.10792 \[cs.CL\] [https://arxiv.org/abs/2308.10792](https://arxiv.org/abs/2308.10792)

[^51]: Qingfei Zhao, Ruobing Wang, Yukuo Cen, Daren Zha, Shicheng Tan, Yuxiao Dong, and Jie Tang. 2024. LongRAG: A Dual-Perspective Retrieval-Augmented Generation Paradigm for Long-Context Question Answering. arXiv:2410.18050 \[cs.CL\] [https://arxiv.org/abs/2410.18050](https://arxiv.org/abs/2410.18050)

[^52]: Lianmin Zheng, Wei-Lin Chiang, Ying Sheng, Siyuan Zhuang, Zhanghao Wu, Yonghao Zhuang, Zi Lin, Zhuohan Li, Dacheng Li, Eric P. Xing, Hao Zhang, Joseph E. Gonzalez, and Ion Stoica. 2023. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. arXiv:2306.05685 \[cs.CL\] [https://arxiv.org/abs/2306.05685](https://arxiv.org/abs/2306.05685)

[^53]: Kunlun Zhu, Yifan Luo, Dingling Xu, Ruobing Wang, Shi Yu, Shuo Wang, Yukun Yan, Zhenghao Liu, Xu Han, Zhiyuan Liu, et al. 2024. Rageval: Scenario specific rag evaluation dataset generation framework. *arXiv preprint arXiv:2408.01262* (2024).