#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_workbench.py — Harness 工作台 SSOT 派生视图守门工具（project-harness 通用版）

设计原则（Soft Rule → Structural Constraint → Automated Check）：
工作台是 View / 投影，不是 Memory / 事实存储层。本脚本用固定字段、条目数与长度上限
把“多写、乱写”在结构上堵住，核对工作台与 P/W/Issue 目录及源文件状态的一致性，
并自动检测声明分支已合并的 W，提示惰性回收。

用法：
    python check_workbench.py                       # 根目录取脚本所在目录的父目录
    python check_workbench.py <项目根目录>
    python check_workbench.py <项目根目录> --max-bytes 12288 --json

退出码：0 = 通过（允许有 WARN）；1 = 存在不合规项；2 = 用法或环境错误。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# Windows 控制台中文输出不崩溃（首句设置编码，不依赖系统代码页）
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

# ========== 机器校验单一真值（SSOT） ==========
# harness/流程.md 仅阐述原则并指向此处口径，不在文档中重复硬编码以下阈值。
MAX_WORKBENCH_BYTES = 8192
MAX_FOCUS_COUNT = 3
MAX_ROW_CHARS = 200
ALLOWED_P_STATUSES = {"进行中", "等待验收", "阻塞", "暂缓", "完成"}
REQUIRED_SECTIONS = (
    "项目信息",
    "当前焦点",
    "工作认领",
    "P 索引",
    "开放 Issue",
    "项目级决定",
    "待办",
)
SECTION_ALIASES = {
    "工作认领": ("工作认领", "活动 W", "工作认领（活动 W）"),
}
P_INDEX_HEADER = ["P", "问题域", "状态", "一句话当前事实", "一句话下一步"]
PLACEHOLDER_CELLS = {"—", "-", "无", "暂无", "无活动任务", "无活动施工", "无开放 Issue", ""}


class WorkbenchChecker:
    def __init__(self, root: Path, max_bytes: int = MAX_WORKBENCH_BYTES):
        self.root = root
        self.workbench = root / "harness" / "工作台.md"
        self.p_dir = root / "harness" / "工作线程"
        self.w_dir = root / "harness" / "施工中"
        self.issue_dir = root / "harness" / "Issue"
        self.max_bytes = max_bytes
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passes: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def ok(self, msg: str) -> None:
        self.passes.append(msg)

    # ---------- 基础工具 ----------

    @staticmethod
    def split_table_row(row: str) -> list[str]:
        """切分表格行：忽略 [[...]] 内部与 \\| 转义的管道符。"""
        parts: list[str] = []
        current: list[str] = []
        in_wikilink = False
        s = row.strip()
        i = 0
        while i < len(s):
            two = s[i : i + 2]
            if two == "[[":
                in_wikilink = True
                current.append("[[")
                i += 2
            elif two == "]]":
                in_wikilink = False
                current.append("]]")
                i += 2
            elif two == "\\|" and i + 2 <= len(s):
                current.append("|")
                i += 2
            elif s[i] == "|" and not in_wikilink:
                parts.append("".join(current).strip())
                current = []
                i += 1
            else:
                current.append(s[i])
                i += 1
        if current:
            parts.append("".join(current).strip())
        if parts and parts[0] == "":
            parts.pop(0)
        if parts and parts[-1] == "":
            parts.pop()
        return parts

    def section(self, content: str, name: str) -> str | None:
        names = SECTION_ALIASES.get(name, (name,))
        return next((body for heading, body in self.sections(content) if heading in names), None)

    @staticmethod
    def sections(content: str) -> list[tuple[str, str]]:
        return re.findall(r"^##[ \t]+([^\n]+)\n(.*?)(?=^##[ \t]|\Z)", content, re.MULTILINE | re.DOTALL)

    @staticmethod
    def table_lines(text: str) -> list[str]:
        return [ln.strip() for ln in text.splitlines() if ln.strip().startswith("|")]

    @staticmethod
    def _status_from_file(path: Path) -> str | None:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
        match = re.search(r"^[ \t]*-?[ \t]*(?:\*\*)?状态[:：](?:\*\*)?[ \t]*(.+)$", text, re.MULTILINE)
        if not match:
            return None
        return match.group(1).strip().strip("*").strip()

    @staticmethod
    def _status_base(status: str | None) -> str | None:
        if not status:
            return None
        return re.split(r"[（(；;，,。\s]", status, maxsplit=1)[0]

    @classmethod
    def _is_closed_issue(cls, path: Path) -> bool:
        status = cls._status_from_file(path)
        base = cls._status_base(status)
        if base in {"已关闭", "关闭", "完成"}:
            return True
        if base == "已解决":
            # “已解决（待现场复验）”仍需在导航层保留。
            return "待" not in (status or "")
        return False

    # ---------- 各项检查 ----------

    def check_size(self, raw_bytes: bytes) -> None:
        size = len(raw_bytes)
        if size > self.max_bytes:
            self.error(
                f"[体积超限] 工作台 {size} 字节 > 护栏 {self.max_bytes} 字节。"
                f"工作台是可丢弃可重建的派生视图，超预算通常意味着施工细节、测试日志或历史流水回灌。"
            )
        else:
            self.ok(f"工作台体积 {size} / {self.max_bytes} 字节")

    def check_encoding(self, path: Path) -> None:
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            self.error("[编码] 工作台含 UTF-8 BOM，应保存为 UTF-8 无 BOM。")
            return
        try:
            raw.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            self.error(f"[编码] 工作台不是严格 UTF-8：{exc}")
            return
        self.ok("工作台为 UTF-8 无 BOM")

    def check_sections(self, content: str) -> None:
        headings = [heading for heading, _ in self.sections(content)]
        matches = {
            name: sum(heading in SECTION_ALIASES.get(name, (name,)) for heading in headings)
            for name in REQUIRED_SECTIONS
        }
        missing = [name for name, count in matches.items() if count == 0]
        duplicates = [name for name, count in matches.items() if count > 1]
        legacy = [name for name in ("当前任务", "最新交付", "变更记录") if name in headings or f"## {name}" in content]
        if missing:
            self.error(f"[结构缺失] 工作台缺少固定章节：{missing}")
        if duplicates:
            self.error(f"[重复章节] 工作台同时存在同名或别名章节：{duplicates}")
        if legacy:
            self.error(
                f"[旧结构] 检测到非派生视图章节 {sorted(set(legacy))}。SSOT 契约下这些内容属于 P/W，"
                f"应逐段回流后从工作台删除。"
            )
        if not missing and not duplicates and not legacy:
            self.ok(f"固定章节齐备且无历史类章节（{len(REQUIRED_SECTIONS)} 段）")

    def check_completed_cemetery(self, content: str) -> None:
        done = re.findall(r"^-\s*\[x\]\s*(.*)$", content, flags=re.MULTILINE)
        if done:
            self.error(
                f"[历史坟场] 工作台存在 {len(done)} 条已完成 `- [x]` 记录。"
                f"完成事实应回流对应 P 的验收条件/已验证事实，并从工作台直接移除。"
            )
        else:
            self.ok("无已完成历史清单堆积 (- [x])")

    def check_focus(self, content: str) -> None:
        text = self.section(content, "当前焦点") or ""
        items = [
            ln.strip()
            for ln in text.splitlines()
            if ln.strip().startswith("- ") or re.match(r"^\d+\.\s+", ln.strip())
        ]
        if len(items) > MAX_FOCUS_COUNT:
            self.error(
                f"[焦点过多] 当前焦点 {len(items)} 条 > 上限 {MAX_FOCUS_COUNT} 条。"
                f"焦点是“此刻最该看的三件事”，不是任务总表。"
            )
        elif not items:
            self.warn("[提示] 当前焦点为空")
        else:
            self.ok(f"当前焦点 {len(items)} / {MAX_FOCUS_COUNT} 条")

    def _check_registration_1to1(
        self,
        content: str,
        section_name: str,
        disk_items: set[str],
        kind: str,
        id_pattern: str,
        disk_paths: dict[str, list[Path]],
    ) -> None:
        text = self.section(content, section_name)
        if text is None:
            return
        lines = self.table_lines(text)
        registered: set[str] = set()
        duplicate_rows: set[str] = set()
        for line in lines[2:] if len(lines) >= 2 else []:
            cols = self.split_table_row(line)
            if not cols:
                continue
            cell = cols[0]
            found = self.cell_ids(cell, id_pattern)
            if found:
                for item in found:
                    if item in registered:
                        duplicate_rows.add(item)
                    registered.add(item)
            elif cell not in PLACEHOLDER_CELLS:
                link = re.search(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", cell)
                name = Path(link.group(1)).name if link else Path(cell).name
                if name:
                    if name in registered:
                        duplicate_rows.add(name)
                    registered.add(name)

        if duplicate_rows:
            self.error(f"[重复登记 {kind}] 工作台同一对象出现多次：{sorted(duplicate_rows)}")
        disk_ids = set(disk_items)
        ghost = registered - disk_ids
        orphan = disk_ids - registered
        if ghost:
            self.error(f"[幽灵 {kind}] 工作台登记但目录中不存在对应文件：{sorted(ghost)}")
        if orphan:
            self.error(f"[遗漏 {kind}] 目录中存在但工作台未登记：{sorted(orphan)}")
        duplicate_files = {item: [path.name for path in paths] for item, paths in disk_paths.items() if len(paths) > 1}
        if duplicate_files:
            self.error(f"[重复文件 {kind}] 目录中同一 ID 对应多个文件：{duplicate_files}")
        if not ghost and not orphan and not duplicate_rows and not duplicate_files:
            self.ok(f"{kind} 与目录 1:1 一致（活动 {len(registered)} 个）")

    def check_w(self, content: str) -> None:
        paths = self._id_paths(self.w_dir, r"W-\d{8}-\d+")
        self._check_registration_1to1(
            content, "工作认领", set(paths), "施工单 W", r"W-\d{8}-\d+", paths
        )

    @classmethod
    def _is_cross_p_or_blocking_issue(cls, path: Path) -> bool:
        """判断开放 Issue 是否为跨 P 或阻塞施工（需挂入工作台），单 P 非阻塞 Issue 可下沉回所属 P。"""
        try:
            all_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return True
        scoped: list[str] = []
        for line in all_lines[:32]:
            if re.match(r"^##[ \t]+(?:建议处理|解决回流)\b", line.strip()):
                break
            scoped.append(line)
        header = "\n".join(scoped)
        if re.search(r"(?<![无不未非])(?:阻塞|阻断)", header):
            return True
        for line in scoped:
            if any(key in line for key in ("关联", "归属", "影响", "受影响")):
                p_ids = set(re.findall(r"P-\d+", line))
                if len(p_ids) >= 2:
                    return True
        return False

    def check_issue(self, content: str) -> None:
        all_paths = self._id_paths(self.issue_dir, r"ISSUE-\d{8}-\d+")
        active_paths = {
            issue_id: paths
            for issue_id, paths in all_paths.items()
            if any(not self._is_closed_issue(path) for path in paths)
        }
        required_paths = {
            issue_id: paths
            for issue_id, paths in active_paths.items()
            if any(self._is_cross_p_or_blocking_issue(path) for path in paths)
        }
        text = self.section(content, "开放 Issue")
        if text is None:
            return
        lines = self.table_lines(text)
        registered: set[str] = set()
        duplicate_rows: set[str] = set()
        for line in lines[2:] if len(lines) >= 2 else []:
            cols = self.split_table_row(line)
            if not cols:
                continue
            cell = cols[0]
            if cell in PLACEHOLDER_CELLS:
                continue
            for item in self.cell_ids(cell, r"ISSUE-\d{8}-\d+"):
                if item in registered:
                    duplicate_rows.add(item)
                registered.add(item)
        if duplicate_rows:
            self.error(f"[重复登记 Issue] 工作台同一对象出现多次：{sorted(duplicate_rows)}")
        ghost = registered - set(active_paths)
        orphan = set(required_paths) - registered
        if ghost:
            self.error(f"[幽灵 Issue] 工作台登记但目录中不存在或已关闭：{sorted(ghost)}")
        if orphan:
            self.error(f"[遗漏 Issue] 跨 P 或阻塞型开放 Issue 未在工作台登记：{sorted(orphan)}")
        duplicate_files = {item: [path.name for path in paths] for item, paths in all_paths.items() if len(paths) > 1}
        if duplicate_files:
            self.error(f"[重复文件 Issue] 目录中同一 ID 对应多个文件：{duplicate_files}")
        if not ghost and not orphan and not duplicate_rows and not duplicate_files:
            self.ok(f"Issue 与目录一致（工作台 {len(registered)} 个 / 磁盘未关闭 {len(active_paths)} 个）")

    def check_reclaimable_w(self) -> None:
        """惰性回收检测：检查活动 W 声明的 Git 分支是否已合并入当前主干。"""
        if not self.w_dir.is_dir():
            return
        proc = subprocess.run(
            ["git", "-C", str(self.root), "branch", "--merged"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.returncode != 0:
            return
        current_branch = ""
        merged: set[str] = set()
        for ln in proc.stdout.splitlines():
            if not ln.strip():
                continue
            name = ln.lstrip("*+ ").strip()
            if ln.startswith("* "):
                current_branch = name
            merged.add(name)
        ignored_branches = {"待填写", "无", "—", "-", "main", "master"}
        if current_branch:
            ignored_branches.add(current_branch)

        reclaimable: list[str] = []
        for w_file in sorted(self.w_dir.glob("W-*.md")):
            try:
                text = w_file.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            match = re.search(r"^[ \t]*-?[ \t]*Git[ \t]*分支[:：][ \t]*(.+)$", text, re.MULTILINE)
            if not match:
                continue
            raw_branch = match.group(1).strip().strip("`")
            branch = re.split(r"[（(\s]", raw_branch, maxsplit=1)[0].strip()
            if not branch or branch in ignored_branches:
                continue
            if branch in merged:
                reclaimable.append(f"{w_file.stem} (branch: {branch})")
                self.warn(
                    f"[RECLAIMABLE] {w_file.stem} 声明的分支 `{branch}` 已合并入当前主干，"
                    f"可惰性回收（回流摘要至 P 并删除 W/worktree）。"
                )
        if not reclaimable:
            self.ok("无待惰性回收的已合并 W")

    @staticmethod
    def cell_ids(cell: str, pattern: str) -> list[str]:
        wiki = re.fullmatch(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", cell)
        markdown = re.fullmatch(r"\[[^\]]+\]\(([^)]+)\)", cell)
        link = wiki or markdown
        value = Path(link.group(1).strip("<>")).name if link else cell
        return re.findall(pattern, value)

    @staticmethod
    def _id_paths(folder: Path, pattern: str) -> dict[str, list[Path]]:
        result: dict[str, list[Path]] = {}
        if not folder.is_dir():
            return result
        for path in folder.glob("*.md"):
            if path.name.lower() == "readme.md":
                continue
            match = re.match(pattern + r"(?!\d)", path.stem)
            if match:
                result.setdefault(match.group(0), []).append(path)
        return result

    def check_p_index(self, content: str) -> None:
        text = self.section(content, "P 索引")
        if text is None:
            return
        lines = self.table_lines(text)
        if len(lines) < 2:
            self.error("[表格缺失] P 索引缺少表格或表头")
            return
        header = self.split_table_row(lines[0])
        if header != P_INDEX_HEADER:
            self.error(
                f"[表头不合规] P 索引表头期望 {P_INDEX_HEADER}，实际 {header}。"
                f"派生视图不允许“当前阶段/验收入口/最近证据”等事实存储列，它们属于 P。"
            )
        rows = lines[2:]
        real_rows = []
        registered_ids: list[str] = []
        p_pattern = r"P-\d+"
        p_paths = self._id_paths(self.p_dir, p_pattern)
        for idx, row in enumerate(rows, start=1):
            head_cells = self.split_table_row(row)
            if head_cells and head_cells[0] in PLACEHOLDER_CELLS:
                continue  # 模板占位行（—）不参与字段与状态校验
            real_rows.append(row)
            if len(row) > MAX_ROW_CHARS:
                self.error(
                    f"[行长超限] P 索引第 {idx} 行 {len(row)} 字符 > {MAX_ROW_CHARS}：{row}"
                )
            cols = self.split_table_row(row)
            if len(cols) >= 3 and cols[2] not in ALLOWED_P_STATUSES:
                self.error(
                    f"[状态非法] P 索引第 {idx} 行状态“{cols[2]}”不在允许集合 "
                    f"{sorted(ALLOWED_P_STATUSES)} 内"
                )
            if cols:
                found = self.cell_ids(cols[0], p_pattern)
                if len(found) != 1:
                    self.error(f"[P 标识非法] P 索引第 {idx} 行应引用一份 P：{cols[0]}")
                registered_ids.extend(found)
                for pid in found:
                    if pid not in p_paths:
                        self.error(f"[缺失 P 文件] 工作台引用 {pid}，但 {self.p_dir} 下无对应文件")
                if len(cols) >= 3 and found and found[0] in p_paths:
                    source_status = self._status_base(self._status_from_file(p_paths[found[0]][0]))
                    if source_status not in ALLOWED_P_STATUSES:
                        self.error(f"[状态非法] {found[0]} 的源文件缺少有效状态：{source_status!r}")
                    elif cols[2] != source_status:
                        self.error(
                            f"[P 状态漂移] {found[0]} 工作台为“{cols[2]}”，"
                            f"文件元信息为“{source_status}”"
                        )
        duplicate_ids = {pid for pid in registered_ids if registered_ids.count(pid) > 1}
        if duplicate_ids:
            self.error(f"[重复登记 P] P 索引同一 ID 出现多次：{sorted(duplicate_ids)}")
        missing_ids = set(p_paths) - set(registered_ids)
        if missing_ids:
            self.error(f"[遗漏 P] 工作线程目录存在但 P 索引未登记：{sorted(missing_ids)}")
        duplicate_files = {pid: paths for pid, paths in p_paths.items() if len(paths) > 1}
        if duplicate_files:
            self.error(
                f"[重复文件 P] 工作线程目录中同一 ID 对应多个文件："
                f"{ {key: [path.name for path in value] for key, value in duplicate_files.items()} }"
            )
        structural_prefixes = (
            "[行长超限]", "[表头不合规]", "[状态非法]", "[缺失 P 文件]",
            "[P 标识非法]", "[P 状态漂移]", "[重复登记 P]", "[遗漏 P]", "[重复文件 P]",
        )
        if not any(e.startswith(structural_prefixes) for e in self.errors):
            self.ok(f"P 索引结构与行预算合规（{len(real_rows)} 条）")

    def check_table_shape(self, content: str, section_name: str, expected_columns: int) -> None:
        text = self.section(content, section_name)
        if text is None:
            return
        raw_lines = text.splitlines()
        row_positions = [index for index, line in enumerate(raw_lines) if line.strip().startswith("|")]
        lines = [raw_lines[index].strip() for index in row_positions]
        if len(lines) < 2:
            self.error(f"[表格缺失] {section_name} 缺少表头或分隔行")
            return
        header = self.split_table_row(lines[0])
        separator = self.split_table_row(lines[1])
        if len(header) != expected_columns or len(separator) != expected_columns:
            self.error(
                f"[表格列数] {section_name} 期望 {expected_columns} 列，"
                f"表头 {len(header)} 列、分隔行 {len(separator)} 列"
            )
        if row_positions[-1] - row_positions[0] + 1 != len(row_positions):
            self.error(f"[断表] {section_name} 的表格行之间存在非表格行")
        if any(not re.fullmatch(r":?-{3,}:?", cell) for cell in separator):
            self.error(f"[表格分隔行] {section_name} 的第二行必须是 Markdown 分隔行")
        malformed = []
        for number, line in enumerate(lines[2:], start=3):
            if len(self.split_table_row(line)) != expected_columns:
                malformed.append(number)
        if malformed:
            self.error(f"[断表] {section_name} 第 {malformed} 行列数不一致")
        if not any(e.startswith(("[表格列数]", "[表格分隔行]", "[断表]")) for e in self.errors):
            self.ok(f"{section_name} 表格列数一致（{expected_columns} 列）")

    def check_dec_rows(self, content: str) -> None:
        text = self.section(content, "项目级决定")
        if text is None:
            return
        lines = self.table_lines(text)
        rows = [
            row
            for row in lines[2:]
            if not (self.split_table_row(row) and self.split_table_row(row)[0] in PLACEHOLDER_CELLS)
        ]
        over = [(i, len(r)) for i, r in enumerate(rows, start=1) if len(r) > MAX_ROW_CHARS]
        if over:
            detail = "；".join(f"第 {i} 行 {n} 字符" for i, n in over)
            self.error(
                f"[决定行超限] 项目级决定每行应为一句话结论 + 适用范围 + 证据指针（≤{MAX_ROW_CHARS} 字符）。"
                f"完整语义（理由、参数、允许差异）唯一归属对应 P 的已确认决定或 docs 规范：{detail}"
            )
        else:
            self.ok(f"项目级决定行预算合规（{len(rows)} 条）")

    def check_links(self, content: str) -> None:
        broken: list[str] = []
        ambiguous: list[str] = []
        unresolved: dict[str, list[str]] = {}
        for link in re.findall(r"\[\[([^\]]+)\]\]", content):
            target = link.split("|", 1)[0].rstrip("\\").split("#", 1)[0].strip()
            if not target:
                continue
            path = Path(target)
            if not target.lower().endswith(".md"):
                path = Path(f"{target}.md")
            if "/" in target or "\\" in target or path.is_absolute():
                choices = {(base / path).resolve() for base in (self.root, self.workbench.parent)}
                matches = sorted(choice for choice in choices if self._within_root(choice) and choice.is_file())
                if not matches:
                    broken.append(f"[[{link}]]")
                elif len(matches) > 1:
                    ambiguous.append(f"[[{link}]]")
                continue
            unresolved.setdefault(path.name, []).append(f"[[{link}]]")

        if unresolved:
            matches_by_name: dict[str, list[str]] = {name: [] for name in unresolved}
            ignored = {".git", ".codegraph", ".obsidian", ".pytest_cache", "__pycache__", "node_modules", "venv", "dist"}
            for folder, directories, filenames in os.walk(self.root):
                directories[:] = sorted(
                    directory for directory in directories
                    if directory not in ignored and not directory.startswith(".venv")
                )
                for name in matches_by_name.keys() & set(filenames):
                    path = Path(folder, name)
                    if self._within_root(path.resolve()):
                        matches_by_name[name].append(str(path.relative_to(self.root)))
            for name, links in unresolved.items():
                matches = matches_by_name[name]
                if not matches:
                    broken.extend(links)
                elif len(matches) > 1:
                    ambiguous.extend(f"{link} -> {matches}" for link in links)
        for text, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content):
            t = target.strip().strip("<>")
            if re.match(r"^(https?:|mailto:|#)", t):
                continue
            relative = t.split("#")[0]
            if not relative:
                continue
            candidate = (self.workbench.parent / relative).resolve()
            if candidate.is_file() and self._within_root(candidate):
                continue
            candidate = (self.root / relative).resolve()
            if candidate.is_file() and self._within_root(candidate):
                continue
            broken.append(f"[{text}]({target})")
        if broken:
            self.error(f"[失效链接] 工作台存在无效引用：{broken}")
        if ambiguous:
            self.error(f"[链接歧义] 工作台链接匹配到多个文件：{ambiguous}")
        if not broken and not ambiguous:
            self.ok("内部链接与双链有效")

    def _within_root(self, path: Path) -> bool:
        try:
            path.relative_to(self.root)
            return True
        except ValueError:
            return False

    def check_evidence_paths(self, content: str) -> None:
        missing = []
        for raw in re.findall(r"`([^`\n]*[/\\][^`\n]*)`", content):
            path = raw.strip().rstrip("/")
            if any(ch in path for ch in "*<>{}（） ") or path.startswith(("http", "~")):
                continue
            target = self.root / path
            if not target.exists() and not (self.root / path.rstrip("/")).exists():
                missing.append(raw)
        if missing:
            self.warn(f"[证据路径待核] 工作台反引号路径未找到对应文件：{sorted(set(missing))}")
        else:
            self.ok("反引号证据路径全部存在")

    # ---------- 主流程 ----------

    def validate(self) -> None:
        if not self.workbench.is_file():
            self.error(f"工作台不存在：{self.workbench}")
            return
        raw = self.workbench.read_bytes()
        content = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
        self.check_size(raw)
        self.check_encoding(self.workbench)
        self.check_sections(content)
        self.check_completed_cemetery(content)
        self.check_focus(content)
        self.check_w(content)
        self.check_reclaimable_w()
        self.check_issue(content)
        self.check_table_shape(content, "工作认领", 5)
        self.check_table_shape(content, "开放 Issue", 5)
        self.check_table_shape(content, "P 索引", 5)
        self.check_p_index(content)
        self.check_dec_rows(content)
        self.check_links(content)
        self.check_evidence_paths(content)

    def run(self) -> bool:
        print("=== Harness 工作台 SSOT 一致性检查 ===")
        print(f"项目根目录：{self.root}")
        print(f"检查目标：{self.workbench}")
        self.validate()
        return self.summary()

    def summary(self) -> bool:
        print("---------------------------------------")
        for line in self.passes:
            print(f"[PASS] {line}")
        for line in self.warnings:
            print(f"[WARN] {line}")
        if self.errors:
            print(f"[FAIL] 校验失败，发现 {len(self.errors)} 处不合规：")
            for line in self.errors:
                print(f"   - {line}")
            return False
        print("[SUCCESS] 工作台符合 SSOT 派生视图与结构护栏契约。")
        return True

    def as_dict(self) -> dict:
        return {
            "schema_version": 1,
            "project_root": str(self.root),
            "passes": self.passes,
            "warnings": self.warnings,
            "errors": self.errors,
            "ok": not self.errors,
        }


def resolve_root(cli_root: str | None) -> Path:
    if cli_root:
        return Path(cli_root).expanduser().resolve()
    here = Path(__file__).resolve().parent
    if here.name.lower() == "harness":
        return here.parent
    return Path.cwd()


def main() -> int:
    parser = argparse.ArgumentParser(description="工作台 SSOT 派生视图与结构护栏守门检查。")
    parser.add_argument("project", nargs="?", help="项目根目录；脚本位于 harness/ 下时可省略")
    parser.add_argument("--max-bytes", type=int, default=MAX_WORKBENCH_BYTES, help="工作台体积护栏")
    parser.add_argument("--json", action="store_true", help="输出稳定 JSON")
    args = parser.parse_args()

    root = resolve_root(args.project)
    if not root.is_dir():
        print(f"错误：项目根目录不存在或不是目录：{root}", file=sys.stderr)
        return 2
    checker = WorkbenchChecker(root, max_bytes=args.max_bytes)
    if args.json:
        checker.validate()
        print(json.dumps(checker.as_dict(), ensure_ascii=False, indent=2))
        return 1 if checker.errors else 0
    return 0 if checker.run() else 1


if __name__ == "__main__":
    raise SystemExit(main())
