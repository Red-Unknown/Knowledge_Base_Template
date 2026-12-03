# 施工中（W）

本目录仅保存**跨天挂起、跨会话接力、或多 Agent 并发**三类场景的轻量施工接力单。单会话可测完闭环的 L1 改动直接在主工作区施工并验证，不强制建 W。

## 命名

使用 `W-YYYYMMDD-01-简短主题.md`。同日并发任务递增序号。

## 生命周期

1. 先读相关 P、代码和测试。
2. 从 `harness/模板/W-模板.md` 创建 W，并在 `Git 分支` 字段绑定独立分支。
3. 多 Agent 并发修改同一仓库时，使用 `python harness/worktree.py create <branch>` 分配独立外部 worktree，并在工作台登记；单 Agent 无需事前文件范围锁。
4. 施工完成后将事实、证据与未解决问题回流所属 P，并将改动合入主干。
5. 由下次会话启动或 `python harness/check_workbench.py` 自动识别 `[RECLAIMABLE]` 后惰性删除 W 并执行 `python harness/worktree.py clean <branch>` 清理（无需人工关闭口令，不建“已完成 W 档案馆”）。

W 的价值是跨会话恢复施工和作为惰性回收锚点，不是证明 Agent 填过表。
