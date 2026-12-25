#!/usr/bin/env python3
""""接口文档体检：供 CI 调用，防止爬虫再次把页面框架写进文档。"""

import argparse
import glob
import os
import re
import subprocess
import sys

DOCS_GLOB = "reference/接口文档/*.md"
PAGE_CHROME = ["热门搜索", "最近搜索", "暂无搜索结果", "登录/注册", "ICP许可证", "公网安备", "使用文档"]
MIN_NONBLANK = 5


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-deletions", type=int, default=3000,
                    help="单个 PR 允许的最大删除行数，超过则失败（0 表示不检查）")
    args = ap.parse_args()

    errors = []
    files = sorted(glob.glob(DOCS_GLOB))
    if not files:
        errors.append(f"没有找到任何文档：{DOCS_GLOB}")
    for path in files:
        text = open(path, encoding="utf-8").read()
        hits = sorted({m for m in PAGE_CHROME if m in text})
        if hits:
            errors.append(f"{path}: 含页面框架标记 {hits}（正文容器选择器可能已失效）")
        nonblank = sum(1 for line in text.splitlines() if line.strip())
        if nonblank < MIN_NONBLANK:
            errors.append(f"{path}: 非空行仅 {nonblank}，正文可能丢失")

    deletions = count_deletions()
    if args.max_deletions and deletions > args.max_deletions:
        errors.append(
            f"本次变更共删除 {deletions} 行，超过阈值 {args.max_deletions}。"
            "若确认是一次性清理，请给 PR 加上 mass-doc-change 标签后重跑。")

    print(f"检查文档 {len(files)} 个，本次删除 {deletions} 行")
    for e in errors[:50]:
        print("ERROR " + e)
    if len(errors) > 50:
        print(f"... 另有 {len(errors) - 50} 条")
    return 1 if errors else 0


def count_deletions() -> int:
    """统计删除行数：PR 上相对目标分支；同步 workflow 里相对 HEAD 的工作区改动。

    本地或既非 PR 也非同步 workflow 时返回 0。
    """
    if os.environ.get("DOCS_CHECK_DIFF_HEAD") == "true":
        diff_args = ["git", "diff", "--numstat", "HEAD"]
    else:
        base = os.environ.get("GITHUB_BASE_REF")
        if not base:
            return 0
        diff_args = ["git", "diff", "--numstat", f"origin/{base}...HEAD"]
    try:
        out = subprocess.run(diff_args, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return 0
    return sum(int(cols[1]) for cols in (line.split("\t") for line in out.splitlines()) if len(cols) == 3 and cols[1].isdigit())


if __name__ == "__main__":
    sys.exit(main())