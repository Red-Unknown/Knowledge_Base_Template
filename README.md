# Knowledge_Base_Template

基于 **LLM Wiki（Librarian & Curator）+ [project-harness](https://github.com/Red-Unknown/project-harness)** 的个人技术知识库模板（Obsidian Vault）。

本模板将「知识资产演化」与「Agent 工程治理」解耦：一方面用五层拓扑防止笔记碎片化和 AI 幻觉污染，另一方面用轻量 `harness/` 工作台与守门脚本控制 Agent 的上下文预算与状态一致性。

---

## 目录结构

```text
Knowledge_Base_Template/
├── AGENTS.md                        # Librarian & Curator 协作协议与硬规则
├── Atlas/                           # 全景导航层（MOC_Index.md、MOC_<Domain>.md）
├── Wiki/<Domain>/                   # 长期沉淀资产（单页完整 + Upsert + 事实等级）
├── Raw/<Notebook>/                  # 原始输入与证据（正文不可变，仅补 Frontmatter）
├── Journal/                         # 演化流水线（只追加，不改写历史）
├── Projects/                        # 研究沙盒与辅助脚本产物（不污染知识库正文）
├── docs/                            # 按需加载的架构、工程与验收规范
└── harness/                         # 派生视图工作台、P/W/Issue 模板、check_workbench.py 与 worktree.py
```

---

## 核心机制

1. **五层知识拓扑与事实等级**
   - 严格区分 **Fact**（规范/代码/实验支撑）、**Observation**（单次环境表象）与 **Heuristic**（工程排障经验），严禁 AI 虚构实验或来源路径。
   - `Raw/` 原文只读、`Journal/` 只追加、`Wiki/` 通过 `##` 章节 Upsert 保持单页完整。
2. **Project Harness 工程治理**
   - `harness/工作台.md` 为薄派生视图（SSOT），由 `python -X utf8 harness/check_workbench.py` 自动守门校验。
   - 支持单会话轻量闭环与多 Agent `worktree.py` 并发隔离。

---

## 快速开始

1. 点击右上角 **Use this template**（或 Clone 本仓库），在 Obsidian 中作为 Vault 打开根目录。
2. 把待整理的笔记放入 `Raw/Inbox/`，让支持 `AGENTS.md` 的编码 Agent 按规范提炼至 `Wiki/<Domain>/` 并更新 `Atlas/MOC_<Domain>.md` 与 `Journal/changelog.md`。
3. 每次任务收尾运行守门检查：

```bash
python -X utf8 harness/check_workbench.py
```

## 相关项目

- [project-harness](https://github.com/Red-Unknown/project-harness)：通用 Agent Harness 初始化、SSOT 守门与 Worktree 隔离套件
- [SKILL_library](https://github.com/Red-Unknown/SKILL_library)：多 Agent 运行时 Skill 主库治理与 12 端编译分发引擎

## License

[MIT](LICENSE)
