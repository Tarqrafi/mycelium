"""记录推测与结果，用于把「潜力」变成可检验的「能力」。

用法：
  python3 shared/tools/predict.py --text "用户希望我有自我" --basis "长期意图措辞/持续投入/另一个你" --context "意图推断"
  python3 shared/tools/predict.py --resolve 20261204-001 --outcome hit --note "用户确认"
  python3 shared/tools/predict.py --stats
"""
import argparse
import datetime
import uuid
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LOG = ROOT / "local" / "predictions.jsonl"


def load():
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]


def save(rows):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text")
    ap.add_argument("--basis")
    ap.add_argument("--context", default="")
    ap.add_argument("--resolve")
    ap.add_argument("--outcome", choices=["hit", "miss", "partial"])
    ap.add_argument("--note", default="")
    ap.add_argument("--stats", action="store_true")
    a = ap.parse_args()
    rows = load()

    if a.stats:
        by_ctx = {}
        for r in rows:
            c = r.get("context") or "(未分类)"
            s = by_ctx.setdefault(c, {"hit": 0, "miss": 0, "partial": 0, "open": 0})
            s[r.get("outcome") or "open"] += 1
        print(json.dumps(by_ctx, ensure_ascii=False, indent=2))
        return

    if a.resolve:
        for r in rows:
            if r["id"] == a.resolve:
                r["outcome"] = a.outcome
                r["note"] = a.note
                r["resolved"] = datetime.datetime.now().isoformat(timespec="seconds")
                save(rows)
                print("resolved", a.resolve, a.outcome)
                return
        print("未找到", a.resolve)
        raise SystemExit(1)

    if not a.text:
        print("需要 --text 或 --stats 或 --resolve")
        raise SystemExit(2)
    pid = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
    rows.append({"id": pid, "time": datetime.datetime.now().isoformat(timespec="seconds"),
                 "text": a.text, "basis": a.basis or "", "context": a.context,
                 "outcome": None, "note": ""})
    save(rows)
    print("recorded", pid)


if __name__ == "__main__":
    main()
