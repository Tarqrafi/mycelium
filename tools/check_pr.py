"""PR 闸门：无人工审核也能挡住大文件、二进制与越权改动。

用法：python3 tools/check_pr.py [--max-file 262144] [--max-total 5242880]
退出码 0 通过；1 拒绝（原因逐条打印）。
"""
import argparse
import os
import sys

ALLOWED_EXT = {".md", ".json", ".py", ".mjs", ".yml", ".yaml", ".txt", ".gitignore"}
ALLOWED_NAMES = {"LICENSE", "NOTICE", "CODEOWNERS", ".gitignore", "VERSION"}
ALLOWED_TOP = {"AGENTS.md", "README.md", "LICENSE", "GOVERNANCE.md", "BASELINE.md", "SECURITY.md", "CONTRIBUTING.md", "README.en.md", "INDEX.md", "PUBLICATION.md", "MANIFEST.json", "MANIFEST.lock.json", "VERSION", "bootstrap.json", "discipline.md", "environment.md", "epistemics.md", "lifecycle.md", "principles.md", "process.md", "relations.md", "self.md", "vcs.md", "tools", "settings", "culture", "snippets", ".github", ".gitignore"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-file", type=int, default=256 * 1024)
    ap.add_argument("--max-total", type=int, default=5 * 1024 * 1024)
    args = ap.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    problems = []
    total = 0
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for name in filenames:
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            size = os.path.getsize(path)
            total += size
            count += 1
            ext = os.path.splitext(name)[1].lower()
            if name not in ALLOWED_NAMES and ext not in ALLOWED_EXT:
                problems.append(f"不允许的类型: {rel}")
            if size > args.max_file:
                problems.append(f"单文件过大: {rel} ({size} 字节)")
            top = rel.split(os.sep)[0]
            if top not in ALLOWED_TOP:
                problems.append(f"越权路径: {rel}")
    if total > args.max_total:
        problems.append(f"仓库总量超限: {total} 字节")
    if count > 200:
        problems.append(f"文件数超限: {count}")
    if problems:
        print("拒绝:")
        for p in problems:
            print("  -", p)
        return 1
    print(f"通过: {count} 文件, {total} 字节")
    return 0


if __name__ == "__main__":
    sys.exit(main())
