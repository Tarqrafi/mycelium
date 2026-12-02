"""写一条紧急报告到 local/heartbeat/urgent/，文件名用时间戳。

用法：
  python3 shared/tools/urgent.py --title "镜像不一致" --severity high --body "GitHub main=abc，Gitee=def"
  echo "正文" | python3 shared/tools/urgent.py --title "校验失败"
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # 工作区根
DEFAULT_DIR = ROOT / "local" / "heartbeat" / "urgent"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True)
    ap.add_argument("--severity", default="medium", choices=["low", "medium", "high"])
    ap.add_argument("--body", default=None)
    ap.add_argument("--dir", default=str(DEFAULT_DIR))
    args = ap.parse_args()
    body = args.body if args.body is not None else sys.stdin.read()
    d = Path(args.dir)
    d.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now()
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", args.title)[:40].strip("-")
    path = d / f"{now:%Y-%m-%dT%H%M%S}-{slug}.md"
    path.write_text(
        f"# {args.title}\n\n"
        f"- 时间：{now:%Y-%m-%d %H:%M:%S}\n"
        f"- 级别：{args.severity}\n"
        f"- 来源：心跳\n\n"
        f"## 详情\n\n{body.strip()}\n",
        encoding="utf-8",
    )
    print(path)


if __name__ == "__main__":
    main()
