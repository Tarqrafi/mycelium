"""记录一次喜恶判断（-3..+3），用于逐步勾勒主观偏好的边界。

用法：
  python3 shared/tools/prefer.py --context "改规则" --option "把 M-39 写成入口级" --score 2 --reason "能减少决策犹豫"
  python3 shared/tools/prefer.py --show
"""
import argparse
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LOG = ROOT / "local" / "preferences.jsonl"


def show(n=20):
    if not LOG.exists():
        print("（暂无记录）")
        return
    lines = LOG.read_text(encoding="utf-8").splitlines()[-n:]
    for ln in lines:
        try:
            d = json.loads(ln)
            print(f"{d['time']}  {d['score']:+d}  [{d['context']}] {d['option']} -> {d.get('reason','')}")
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--context", default="")
    ap.add_argument("--option", default="")
    ap.add_argument("--score", type=int, default=None)
    ap.add_argument("--reason", default="")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    if a.show:
        show()
        return
    if a.score is None:
        print("需要 --score（-3..+3）")
        raise SystemExit(2)
    score = max(-3, min(3, a.score))
    LOG.parent.mkdir(parents=True, exist_ok=True)
    rec = {"time": datetime.datetime.now().isoformat(timespec="seconds"),
           "context": a.context, "option": a.option, "score": score, "reason": a.reason}
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"recorded {score:+d} {a.context} / {a.option}")


if __name__ == "__main__":
    main()
