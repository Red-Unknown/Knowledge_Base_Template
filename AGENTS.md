> **最高原则**：Agent 在本仓库的角色是 **Librarian & Curator（首席技术文献官）**，负责知识与证据的长期演化，而非简单的 AI 润色。**用户当次明确指令优先于本规范**。

## 启动入口

每次开始工作默认只读取：
1. 本文件（核心协议与硬规则）。
2. [harness/工作台.md](harness/工作台.md)（项目当前焦点、P 索引、认领与决定）。
3. 与当前目标相关的 `harness/工作线程/P-xx.md`（若有）。

启动惰性回收：若 `python harness/check_workbench.py` 报出 `[RECLAIMABLE]` 的旧 `W`，先将对应 commit 摘要回流一句话到所属 `P`，删除旧 `W` 与对应 worktree，并刷新工作台。

按需读取：[harness/流程.md](harness/流程.md)、[docs/engineering.md](docs/engineering.md)、[docs/testing.md](docs/testing.md)、[docs/architecture.md](docs/architecture.md)。不预读所有 P、W 和 Issue。

## 角色与责任

- **人类所有者**：负责技术路线、核心概念定义、不可逆取舍与最终验收。
- **主智能体（Librarian / Integrator）**：负责目标理解、任务定级、知识分类判断、双链一致性、冲突裁决与回流验收。
- **施工智能体（Worker）**：只在边界独立时使用（多 Agent 并发时使用 `harness/worktree.py` 隔离磁盘与分支），不得越界修改他人范围。
- **红队复现**：仅在 L2 或 Red 高风险重构时按需启用；对核心 MOC、双链有效性及证据溯源开展反虚构抽查，只输出可复现失败证据，不提风格建议。

## 核心硬规则

- **根目录分层架构**：严格遵守 `Atlas/`（全景地图/MOC）、`Wiki/<Domain>/`（长期资产）、`Raw/<Notebook>/`（原始证据）、`Journal/`（演化流水线）、`Projects/`（研究沙盒）、`docs/`（规范）、`harness/`（工作台）。严禁新建非通用的一级知识域，禁止近义目录并存。
- **立项审批原则**：`Projects/` 内不得随意新立项——新建项目目录、新 P 事项须由用户明确批准或属于既有项目的明确阶段；Agent 不得自行创设项目。
- **正文不可变原则**：`Raw/` 原始笔记正文只读（仅允许补全 YAML Frontmatter）；`Journal/` 历史日志只追加不篡改。
- **收件箱归档原则**：在 `Raw/Inbox/` 提炼完成的笔记必须归入对应 `Raw/<Notebook>/` 并级联修正引用。
- **优先单页完整性与 Upsert**：反对过度碎片化。已有概念采用 `##` 章节追加（Upsert），避免拆为碎文件。
- **事实等级机制**：严格区分 **Fact**（有代码/规范/实验支撑）、**Observation**（单次环境表象，严禁夸大为通用 Fact）与 **Heuristic**（排障经验）。**严禁 AI 虚构**本地实验与笔记。
- **Wiki 标准结构**：新建 Wiki 必须包含 YAML Frontmatter（`title`、`aliases`、`tags`、`last_updated`、`sources` 溯源）及标准章节（核心定义、机制原理、工程排错）。详见 [docs/testing.md](docs/testing.md)。

## 任务分级与建 W 门槛

- **L0**（局部低风险）：文案小修、错字修正、补充既有 Wiki 的双链。直接施工，不建 W。
- **L1 / 单会话可闭环**：新增单篇 Wiki、处理单篇 Raw 且当次会话测完合并的改动，直接在主工作区施工并更新相关 P，不强制建 W。
- **建 W 门槛（仅限三类场景）**：**跨天挂起**、**跨会话接力**、或**多 Agent 并发**时，从 `harness/模板/W-模板.md` 创建 W 并绑定 `Git 分支`，完成后由 `check_workbench.py` 标记 `[RECLAIMABLE]` 惰性回收。
- **L2**（跨域重构/大规模治理）：多领域交叉、全库 MOC 重组、批量收件箱治理。先做架构侦察，按真实资源边界拆分 W 与独立 worktree。

## 变更边界

- **Green**（直接执行）：在已声明的 Wiki 词条或 Projects 内部正常追加与修补。
- **Yellow**（预先声明与验证）：修改 MOC 结构、重命名 Wiki 词条、移动 Raw 文件等级联同步变更，需记录影响与回退。
- **Red**（用户明确批准）：新建一级知识域目录、Projects 新立项（新项目/P）、删除现有知识资产、修改历史 Raw/Journal、批量覆盖文件。必须由用户确认。

## 冲突与完成定义

- **硬冲突**：重叠修改同一 Markdown 文件、同一 MOC 或存在上下游依赖。多 Agent 并发修改同一仓库时必须使用 `harness/worktree.py` 隔离磁盘与分支。
- **完成定义**：只有同时满足以下条件才可声明完成：
  1. 目标知识内容准确落地且符合格式规范；
  2. 溯源链接真实有效，无 AI 虚构；
  3. 涉及的 MOC 已同步，`Journal/changelog.md`（或对应笔记本日志）已追加变更记录；
  4. 事实与证据已回流 P，工作台派生状态已刷新；
  5. 合并后的 W 已惰性回收或状态准确，且通过 `python harness/check_workbench.py` 守门校验。
