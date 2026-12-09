#!/usr/bin/env python3
"""按信任级生成分批拉取计划；不 fetch、不 merge。

用法：
  python3 tools/sync_plan.py --repo <path> --from <ref> --to <ref> --trust stranger
"""
import argparse
import subprocess
import sys

BATCH = {"own": 0, "trusted": 20, "known": 5, "stranger": 1}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--from", dest="base", required=True)
    ap.add_argument("--to", dest="head", required=True)
    ap.add_argument("--trust", choices=BATCH, default="stranger")
    ap.add_argument("--batch", type=int, default=0)
    a = ap.parse_args()

    r = subprocess.run(
        ["git", "log", "--reverse", "--format=%h %an %s", f"{a.base}..{a.head}"],
        cwd=a.repo, capture_output=True, text=True,
    )
    if r.returncode:
        print(r.stderr.strip() or "git log 失败", file=sys.stderr)
        return 1
    commits = [x for x in r.stdout.splitlines() if x.strip()]
    if not commits:
        print("没有需要拉取的提交")
        return 0

    size = a.batch or BATCH[a.trust]
    n = len(commits) if size == 0 else size
    print(f"trust={a.trust} batch={n} total={len(commits)}")
    for i in range(0, len(commits), n):
        chunk = commits[i:i + n]
        print(f"\n-- batch {i // n + 1} ({len(chunk)}) --")
        for c in chunk:
            print(c)
        print("  审查: diff / audit_public / verify / 测试")
        print("  通过后重算信任；异常即停")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
