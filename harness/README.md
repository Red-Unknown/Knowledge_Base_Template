# Harness 协作套件

这是一套安装到项目中的 Agent Harness。它把“每次都必须知道的规则”和“需要时才读取的运行手册”分开，避免把 `AGENTS.md` 变成一整本规章制度。

## 设计目标

- `AGENTS.md` 保持短小，只保存角色、硬规则、启动入口和决策边界。
- 工作台是薄派生视图（View），不是第二事实来源；删掉它能由 P/W/Issue 完全重建。
- Harness 只索引和压缩已验证事实，不替代代码、测试、配置与运行结果。
- 仅跨天挂起、跨会话接力或多 Agent 并发时建 W；单会话可闭环改动不强制建 W。
- 多 Agent 并发通过 `harness/worktree.py` 物理隔离磁盘与分支，不再靠手写事前文件范围锁。
- 合并后 W 依赖 `Git 分支` 与 `check_workbench.py` 的 `[RECLAIMABLE]` 自动检测惰性回收，取消人工关闭口令。
- 反复失效的约束靠结构固化与脚本守门，不靠提醒：固定字段与上限 + `check_workbench.py`。

## 目录

    AGENTS.md
    docs/
      engineering.md
      testing.md
      architecture.md
    harness/
      README.md
      工作台.md
      流程.md
      check_workbench.py
      worktree.py
      工作线程/
      施工中/
      Issue/
      模板/

## 启用

1. 通过初始化或渐进改造将本套件接入项目根目录（不覆盖项目既有 `README.md`）。
2. 在 `harness/工作台.md` 填写项目长期目标、当前焦点与投影行；它只是派生视图，事实本体写进 P、W 与 `docs/`。
3. 在 `docs/engineering.md` 与 `docs/testing.md` 补充项目真实环境、版本控制/索引基线与测试命令。
4. 若项目已有 `AGENTS.md`，保留现有项目硬规则，合并本套件的导航、证据原则和任务分级；不要直接覆盖。
5. 首次任务只创建真实需要的 P/W，不要为了“初始化完整”而制造空记录。
6. Git 跟踪 `AGENTS.md`、`docs/` 与 `harness/` 主体（仅忽略 `harness/.reviews/` 等临时过程文件）；若启用 CodeGraph，务必在根 `.gitignore` 忽略 `.codegraph/`。

## 日常入口

| 工作类型 | 默认读取 | 需要创建 |
|---|---|---|
| L0：局部、低风险、可直接验证 | `AGENTS.md`、工作台、相关代码和测试 | 无 |
| L1 单会话闭环：单会话测完合并 | 上述内容、相关 P | 无（必要时补或更新 P） |
| L1/跨会话或并发：跨天、接力或并发 | 上述内容、相关 P、流程 | P（若不存在）、W（绑定 `Git 分支`）及按需 worktree |
| L2：跨模块、共享契约或核心流程 | 上述内容、架构与测试规范 | 架构侦察、P、按需 W 与 worktree |

## 维护准则

- 工作台只放项目级投影与导航：焦点 ≤ 3 条、工作认领 5 列且与目录 1:1、P 索引固定 5 列且每行 ≤ 200 字符、开放 Issue 仅挂跨 P/阻塞条目、体积 ≤ 8KB；不写施工过程、历史流水和 `- [x]` 坟场。
- 项目级决定在工作台只留“一句话结论 + 适用范围 + 真值指针”；长语义归所属 P 或 `docs/`。
- 收尾前跑 `python harness/check_workbench.py`，不通过不算完成；发现 `[RECLAIMABLE]` 时惰性回流并清理 W/worktree。
- P 只放长期问题域的当前有效上下文，不按文件或模块机械拆分。
- Issue 只同步跨任务问题、阻塞和风险，不自动变成任务。
- 所有“已完成”“已支持”“已通过”都必须带可定位证据；没有证据时写成假设或待验证。
