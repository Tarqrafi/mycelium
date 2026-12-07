#!/usr/bin/env python3
"""把共享知识库的接入块写入当前（或指定）工作区的 AGENTS.md。

性质：幂等、块外内容逐字节不动、保留原文件的 BOM 与换行风格。

用法：
  python bootstrap.py                 目标 = 当前目录
  python bootstrap.py --target <dir>  指定工作区根
  python bootstrap.py --dry-run       只报告将要做什么，不落盘
  python bootstrap.py --force         即使在默认工作区也写入

跳过条件：目标含 .dsh-no-bootstrap；目标是知识库所属的默认工作区（除非 --force）。
退出码：0 = written / unchanged / skipped 均成功；1 = 失败。
"""
import json
import re
import sys
from pathlib import Path

KB = Path(__file__).resolve().parent.parent
DEFAULT_WORKSPACE = KB.parent
MANIFEST = KB / "MANIFEST.json"
BOOTSTRAP = KB / "bootstrap.json"
OPT_OUT = ".dsh-no-bootstrap"
BEGIN = "<!-- BEGIN dsh-shared:{id} v{version} -->"
END = "<!-- END dsh-shared:{id} -->"
FRONTMATTER = re.compile(r"^---\r?\n.*?\r?\n---\r?\n", re.S)


def read_text(path: Path) -> str:
    # 按字节解码，避开文本模式的通用换行转换——CRLF 必须原样保留
    return path.read_bytes().decode("utf-8-sig")


def block_pattern(block_id: str) -> re.Pattern:
    prefix = r"<!-- BEGIN dsh-shared:" + re.escape(block_id) + r"\b[^>]*-->"
    suffix = r"<!-- END dsh-shared:" + re.escape(block_id) + r" -->"
    return re.compile(prefix + r".*?" + suffix, re.S)


def build_block(block_id: str, version: str, body: str, eol: str) -> str:
    # 正文可能来自 LF 文件，整段归一化到目标文件的换行风格
    body = body.strip("\r\n").replace("\r\n", "\n").replace("\n", eol)
    lines = [
        BEGIN.format(id=block_id, version=version),
        body,
        END.format(id=block_id),
    ]
    return eol.join(lines) + eol


def splice(text: str, block_text: str, block_id: str, position: str, eol: str) -> tuple:
    pattern = block_pattern(block_id)
    if pattern.search(text):
        return pattern.sub(lambda _: block_text.rstrip(eol), text, count=1), "replaced"

    if position == "append":
        separator = "" if not text else (eol if text.endswith(eol) else eol + eol)
        return text + separator + block_text, "inserted"

    front = FRONTMATTER.match(text)
    if front:
        head, rest = text[: front.end()], text[front.end():]
        return head + block_text + (eol + rest.lstrip("\r\n") if rest.strip() else ""), "inserted"
    return block_text + eol + text.lstrip("\r\n") if text.strip() else block_text, "inserted"


def main() -> int:
    args = sys.argv[1:]
    dry_run = "--dry-run" in args
    force = "--force" in args
    target = None
    if "--target" in args:
        index = args.index("--target")
        if index + 1 >= len(args):
            print("失败：--target 缺少目录参数")
            return 1
        target = Path(args[index + 1]).resolve()
    else:
        target = Path.cwd().resolve()

    if not target.is_dir():
        print(f"失败：目标不是目录：{target}")
        return 1
    if not force and (target == DEFAULT_WORKSPACE or DEFAULT_WORKSPACE in target.parents):
        print(f"skipped：目标是默认工作区或其子目录（{target}），无需注入")
        return 0
    if (target / OPT_OUT).exists():
        print(f"skipped：目标含 {OPT_OUT}，已声明不注入")
        return 0

    manifest = json.loads(read_text(MANIFEST))
    version = read_text(KB / "VERSION").strip()
    token = manifest.get("path_token", "@KB_ROOT@")
    blocks = json.loads(read_text(BOOTSTRAP)).get("blocks", [])
    results = []
    for block in blocks:
        source = KB / block["source"]
        if not source.is_file():
            print(f"失败：块 {block['id']} 的 source 不存在：{block['source']}")
            return 1
        path = target / block["target"]
        original_raw = path.read_bytes() if path.is_file() else b""
        has_bom = original_raw.startswith(b"\xef\xbb\xbf")
        original = read_text(path) if path.is_file() else ""
        eol = "\r\n" if b"\r\n" in original_raw else "\n"

        # 占位符替换为本机绝对路径（KB.parent 用 pathlib，自动使用本机分隔符）
        body = read_text(source).replace(token, str(KB.parent))
        block_text = build_block(block["id"], version, body, eol)
        updated, action = splice(original, block_text, block["id"], block.get("position", "top"), eol)
        payload = updated.encode("utf-8")
        if has_bom:
            payload = b"\xef\xbb\xbf" + payload
        if payload == original_raw:
            results.append(f"{block['target']}: unchanged ({block['id']}, v{version})")
            continue
        results.append(f"{block['target']}: {action} ({block['id']}, v{version})")
        if not dry_run:
            path.write_bytes(payload)

    prefix = "[dry-run] " if dry_run else ""
    for line in results:
        print(prefix + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
