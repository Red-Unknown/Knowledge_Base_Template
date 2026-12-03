#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
worktree.py — Harness 极简 Git Worktree 生命周期管理脚本

用于多 Agent 并发修改同一仓库时隔离磁盘工作区。
统一将 worktree 放置在仓库外部目录（默认：<repo_parent>/.worktrees/<repo>-<safe_branch>）。

局限说明：
    worktree 仅隔离磁盘文件与 Git 分支；并发启动本地服务、数据库或使用固定端口/缓存路径时，
    仍需各自隔离端口与数据目录，避免共享状态冲突。

用法：
    python harness/worktree.py create <branch> [--base HEAD]
    python harness/worktree.py list
    python harness/worktree.py clean <branch> [--force]
    python worktree.py --repo <项目根目录> list
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

# 允许按白名单同步到新建 worktree 的未跟踪本地配置文件（不存在则跳过并提示）
CONFIG_WHITELIST: tuple[str, ...] = (
    ".env",
    ".env.local",
    "secrets.env",
)


def run_git(repo: Path, args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def resolve_repo(cli_repo: str | None = None) -> Path:
    if cli_repo:
        candidate = Path(cli_repo).expanduser().resolve()
    else:
        here = Path(__file__).resolve().parent
        candidate = here.parent if here.name.lower() == "harness" else Path.cwd()
    if not candidate.is_dir():
        raise RuntimeError(f"项目目录不存在或不是目录：{candidate}")
    proc = run_git(candidate, ["rev-parse", "--show-toplevel"], check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"当前目录不是有效的 Git 仓库：{candidate}\n{proc.stderr.strip()}")
    return Path(proc.stdout.strip()).resolve()


def safe_dir_name(branch: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", branch).strip("-") or "worktree"


def worktrees_root(repo: Path) -> Path:
    return repo.parent / ".worktrees"


def cmd_create(repo: Path, branch: str, base: str) -> int:
    wt_root = worktrees_root(repo)
    wt_root.mkdir(parents=True, exist_ok=True)
    target = wt_root / f"{repo.name}-{safe_dir_name(branch)}"
    if target.exists():
        print(f"[FAIL] 目标 worktree 目录已存在：{target}", file=sys.stderr)
        return 1

    branch_exists = run_git(repo, ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"], check=False).returncode == 0
    if branch_exists:
        proc = run_git(repo, ["worktree", "add", str(target), branch], check=False)
    else:
        proc = run_git(repo, ["worktree", "add", "-b", branch, str(target), base], check=False)

    if proc.returncode != 0:
        print(f"[FAIL] 创建 worktree 失败：{proc.stderr.strip()}", file=sys.stderr)
        return proc.returncode

    copied: list[str] = []
    skipped: list[str] = []
    for rel in CONFIG_WHITELIST:
        src = repo / rel
        if src.is_file():
            dst = target / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(rel)
        else:
            skipped.append(rel)

    print(f"[OK] 已创建 worktree：{target}")
    print(f"     分支：{branch}")
    if copied:
        print(f"     已同步配置：{', '.join(copied)}")
    if skipped:
        print(f"     跳过不存在的白名单配置：{', '.join(skipped)}")
    print("     提示：worktree 仅隔离磁盘文件，并发起本地服务/测试库时仍需避免端口与共享库冲突。")
    return 0


def cmd_list(repo: Path) -> int:
    proc = run_git(repo, ["worktree", "list", "--porcelain"], check=False)
    if proc.returncode != 0:
        print(f"[FAIL] 列出 worktree 失败：{proc.stderr.strip()}", file=sys.stderr)
        return proc.returncode

    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in proc.stdout.splitlines():
        if not line.strip():
            if current:
                entries.append(current)
                current = {}
            continue
        key, _, val = line.partition(" ")
        current[key] = val.strip()
    if current:
        entries.append(current)

    for entry in entries:
        path = entry.get("worktree", "")
        branch = entry.get("branch", "(detached)").removeprefix("refs/heads/")
        head = entry.get("HEAD", "")[:8]
        print(f"- {branch}  [{head}]  -> {path}")
    return 0


def find_worktree_for_branch(repo: Path, branch: str) -> Path | None:
    proc = run_git(repo, ["worktree", "list", "--porcelain"], check=False)
    if proc.returncode != 0:
        return None
    current_path: str | None = None
    target_ref = f"refs/heads/{branch}"
    for line in proc.stdout.splitlines():
        if line.startswith("worktree "):
            current_path = line[len("worktree ") :].strip()
        elif line.startswith("branch ") and current_path:
            if line[len("branch ") :].strip() == target_ref:
                return Path(current_path)
        elif not line.strip():
            current_path = None
    fallback = worktrees_root(repo) / f"{repo.name}-{safe_dir_name(branch)}"
    return fallback if fallback.exists() else None


def cmd_clean(repo: Path, branch: str, force: bool) -> int:
    wt_path = find_worktree_for_branch(repo, branch)
    if wt_path and wt_path.resolve() == repo.resolve():
        print(f"[FAIL] 拒绝清理主工作区：{wt_path}", file=sys.stderr)
        return 1

    if wt_path and wt_path.exists():
        status = run_git(wt_path, ["status", "--porcelain"], check=False)
        if status.returncode == 0 and status.stdout.strip() and not force:
            print(f"[FAIL] worktree 存在未提交改动，拒绝清理（可加 --force 强制）：{wt_path}", file=sys.stderr)
            return 1
        rm_args = ["worktree", "remove"]
        if force:
            rm_args.append("--force")
        rm_args.append(str(wt_path))
        proc = run_git(repo, rm_args, check=False)
        if proc.returncode != 0:
            print(f"[FAIL] 移除 worktree 失败：{proc.stderr.strip()}", file=sys.stderr)
            return proc.returncode
        print(f"[OK] 已移除 worktree：{wt_path}")
    else:
        print(f"[INFO] 未找到分支 `{branch}` 对应的 worktree，继续检查分支清理。")

    branch_exists = run_git(repo, ["show-ref", "--verify", "--quiet", f"refs/heads/{branch}"], check=False).returncode == 0
    if branch_exists:
        del_flag = "-D" if force else "-d"
        proc = run_git(repo, ["branch", del_flag, branch], check=False)
        if proc.returncode != 0:
            print(f"[WARN] 分支 `{branch}` 未合并或删除失败（可用 --force 强制删除）：{proc.stderr.strip()}")
            return 1
        print(f"[OK] 已删除分支：{branch}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Harness 极简 Git Worktree 生命周期管理工具。")
    parser.add_argument("--repo", help="目标 Git 仓库根目录；脚本位于 harness/ 下时可省略")
    sub = parser.add_subparsers(dest="command", required=True)

    p_create = sub.add_parser("create", help="在仓库外部创建独立 worktree 与分支")
    p_create.add_argument("branch", help="新分支或已有分支名")
    p_create.add_argument("--base", default="HEAD", help="新建分支起点（默认 HEAD）")

    sub.add_parser("list", help="列出当前仓库所有 worktree")

    p_clean = sub.add_parser("clean", help="安全清理指定分支的 worktree 与已合并分支")
    p_clean.add_argument("branch", help="待清理的分支名")
    p_clean.add_argument("--force", action="store_true", help="强制清理未提交改动或未合并分支")

    args = parser.parse_args()
    try:
        repo = resolve_repo(args.repo)
    except RuntimeError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 2

    if args.command == "create":
        return cmd_create(repo, args.branch, args.base)
    if args.command == "list":
        return cmd_list(repo)
    if args.command == "clean":
        return cmd_clean(repo, args.branch, args.force)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
