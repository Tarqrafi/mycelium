"""入口改动检查：AGENTS.md 自上次评估后的内容改动（G-35 / CK-18）。

用法：
  python3 tools/churn_check.py                 # 自上次自我进化评估后
  python3 tools/churn_check.py --days 7        # 最近 7 天总量（诊断）
  python3 tools/churn_check.py --threshold 5
退出码 1 = 超过阈值。
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=None)
    ap.add_argument("--threshold", type=int, default=5)
    a = ap.parse_args()
    if a.days is None:
        try:
            import json
            st = json.loads((ROOT / "local" / "evolution" / "state.json").read_text(encoding="utf-8"))
            last = st.get("last_closed", {}).get("closed", "")
            since = last[:10] if last else "7 days ago"
            label = f"自上次评估（{since}）"
        except Exception:
            since = "7 days ago"
            label = "最近 7 天"
    else:
        since = f"{a.days} days"
        label = f"最近 {a.days} 天"
    out = subprocess.run(["git", "log", f"--since={since}", "--format=%H", "--", "AGENTS.md"],
                         cwd=ROOT, capture_output=True, text=True).stdout.split()
    content = 0
    version_only = 0
    for h in out:
        diff = subprocess.run(["git", "show", "--format=", "--unified=0", h, "--", "AGENTS.md"],
                              cwd=ROOT, capture_output=True, text=True).stdout
        changed = [ln for ln in diff.splitlines()
                   if ln.startswith(("+", "-")) and not ln.startswith(("+++", "---"))]
        if not changed:
            continue
        if all("版本" in ln or "MANIFEST" in ln for ln in changed):
            version_only += 1
        else:
            content += 1
    print(f"AGENTS.md {label}：内容改动 {content} 次，仅版本 {version_only} 次")
    if content > a.threshold:
        print(f"超过阈值 {a.threshold}：按 M-80/M-81 先开 EVO 评估，再做结构重构（G-35）")
        return 1
    print("未超阈值")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
