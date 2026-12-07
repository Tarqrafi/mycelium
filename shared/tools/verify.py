#!/usr/bin/env python3
"""共享知识库完整性校验。

用法：
  python tools/verify.py           校验：文件齐全、sha256 匹配、规则 ID 唯一定义、引用不悬空、INDEX 覆盖、相对链接可解析
  python tools/verify.py --update  重算并写回 MANIFEST.json 的 sha256（改内容后执行）

退出码：0 通过；1 失败。无第三方依赖。
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "MANIFEST.json"
LOCK_PATH = ROOT / "MANIFEST.lock.json"

# 规则 ID：定义 = 表格行首或以 "- `ID`" 开头的列表项；其余出现视为引用
ID_PATTERN = re.compile(r"\b([CRTNXSEDPVLKGFMY]-\d{2})\b")
DEF_TABLE = re.compile(r"^\|\s*`?([CRTNXSEDPVLKGFMY]-\d{2})`?\s*\|")
DEF_BULLET = re.compile(r"^- `([CRTNXSEDPVLKGFMY]-\d{2})`")

# 硬编码绝对路径检测（跨机可移植性）
HARDCODED_PATH = re.compile(r"[A-Za-z]:\\|/Users/|/home/")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def encoding_problems(path: Path, label: str) -> list:
    raw = path.read_bytes()
    found = []
    if raw.startswith(b"\xef\xbb\xbf"):
        found.append(f"E-07 违反：{label} 含 UTF-8 BOM")
    if b"\r\n" in raw:
        found.append(f"E-07 违反：{label} 使用 CRLF 换行")
    return found


def frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    fields = {}
    for line in text[4:end].split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def main() -> int:
    update = "--update" in sys.argv
    problems = []

    if not MANIFEST_PATH.is_file():
        print("校验失败：MANIFEST.json 不存在")
        return 1
    manifest = json.loads(read_text(MANIFEST_PATH))
    version_path = ROOT / "VERSION"
    version_text = version_path.read_text(encoding="utf-8").strip() if version_path.is_file() else ""
    if not re.fullmatch(r"\d+\.\d+\.\d+\.\d+", version_text):
        problems.append(f"VERSION 不符合「架构.模块.功能.修改」四段数字格式：{version_text}")
    manifest_encoding = encoding_problems(MANIFEST_PATH, "MANIFEST.json")
    if not update:
        # --update 会按字节重写为 LF，旧行尾不算失败
        problems.extend(manifest_encoding)
    lock = json.loads(read_text(LOCK_PATH)) if LOCK_PATH.is_file() else {"docs": []}
    docs = lock.get("docs", [])
    if not docs:
        problems.append("MANIFEST.lock.json 的 docs 为空")

    definitions = {}
    citations = {}
    for doc in docs:
        path = ROOT / doc["path"]
        if not path.is_file():
            problems.append(f"缺文件：{doc['path']}")
            continue
        text = read_text(path)
        problems.extend(encoding_problems(path, doc["path"]))
        actual = digest(path)
        if update:
            doc["sha256"] = actual
        elif doc.get("sha256") != actual:
            problems.append(f"sha256 不匹配：{doc['path']}（改完执行 --update）")

        meta = frontmatter(text)
        if meta.get("doc") != path.stem:
            problems.append(f"frontmatter doc 不符：{doc['path']} 期望 {path.stem}，实际 {meta.get('doc')}")

        for line in text.split("\n"):
            match = DEF_TABLE.match(line) or DEF_BULLET.match(line)
            if match:
                rule_id = match.group(1)
                if rule_id in definitions:
                    problems.append(f"规则 ID 重复定义：{rule_id}（{definitions[rule_id]} 与 {doc['path']}）")
                else:
                    definitions[rule_id] = doc["path"]
        for rule_id in ID_PATTERN.findall(text):
            citations.setdefault(rule_id, doc["path"])

        for target in re.findall(r"\]\((?!https?:|#)([^)\s]+)", text):
            if not (path.parent / target).resolve().exists():
                problems.append(f"死链：{doc['path']} -> {target}")

    for rule_id, where in citations.items():
        if rule_id not in definitions:
            problems.append(f"引用了未定义的规则 ID：{rule_id}（出现在 {where}）")

    index_path = ROOT / "INDEX.md"
    if index_path.is_file():
        index_text = read_text(index_path)
        for doc in docs:
            if doc.get("kind") == "index":
                continue
            if doc["path"] not in index_text:
                problems.append(f"INDEX.md 未列出文档：{doc['path']}")

    root_agents = ROOT.parent / "AGENTS.md"
    snippet = ROOT / "snippets" / "project-AGENTS.md"

    entry = manifest.get("entry")
    if entry and not (ROOT / entry).resolve().is_file():
        problems.append(f"MANIFEST.entry 指向的文件不存在：{entry}")

    if not root_agents.is_file():
        problems.append("缺跨工作区入口：根 AGENTS.md")
    else:
        entry_text = read_text(root_agents)
        if "shared/VERSION" not in entry_text:
            problems.append("根 AGENTS.md 未指向 shared/VERSION（版本单一源）")
        for name in ("shared/INDEX.md", "shared/settings/INDEX.md"):
            if name not in entry_text:
                problems.append(f"根 AGENTS.md 未指向 {name}")
        if "bootstrap.py" not in entry_text:
            problems.append("根 AGENTS.md 未说明自动接入命令 bootstrap.py")
        if HARDCODED_PATH.search(entry_text):
            problems.append("根 AGENTS.md 含硬编码绝对路径（应改用「本文件所在目录」）")

    bootstrap_path = ROOT / manifest.get("bootstrap", "bootstrap.json")
    if not bootstrap_path.is_file():
        problems.append(f"缺接入配置：{manifest.get('bootstrap')}")
    else:
        config = json.loads(read_text(bootstrap_path))
        block_ids = set()
        for block in config.get("blocks", []):
            block_id = block.get("id", "")
            if not block_id:
                problems.append("bootstrap.json 存在缺 id 的接入块")
            elif block_id in block_ids:
                problems.append(f"bootstrap.json 块 id 重复：{block_id}")
            else:
                block_ids.add(block_id)
            source = block.get("source", "")
            if not source or not (ROOT / source).is_file():
                problems.append(f"bootstrap.json 块 {block_id or '?'} 的 source 不存在：{source or '(空)'}")
            if not block.get("target"):
                problems.append(f"bootstrap.json 块 {block_id or '?'} 缺 target")
        if not config.get("blocks"):
            problems.append("bootstrap.json 未定义任何接入块")

    if snippet.is_file():
        snippet_text = read_text(snippet)
        token = manifest.get("path_token", "@KB_ROOT@")
        if token not in snippet_text:
            problems.append(f"snippets/project-AGENTS.md 缺少 {token} 占位（会硬编码本机路径）")
        if HARDCODED_PATH.search(snippet_text):
            problems.append("snippets/project-AGENTS.md 含硬编码绝对路径（应改用占位符）")
        for marker in ("MUST", "NEVER", "SHOULD"):
            if marker not in snippet_text:
                problems.append(f"snippets/project-AGENTS.md 缺少裁决说明：{marker}")

    for tool in (ROOT / "tools").glob("bootstrap*.py"):
        found = HARDCODED_PATH.search(read_text(tool))
        if found:
            problems.append(f"E-10 违反：{tool.name} 含硬编码绝对路径（{found.group(0)}）")

    if not definitions:
        problems.append("未发现任何规则定义")

    if update:
        # 按字节写入，避免 Windows 文本模式把 LF 变成 CRLF（E-07）
        manifest.pop("docs", None)
        payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        MANIFEST_PATH.write_bytes(payload)
        lock["schema"] = 1
        lock["docs"] = docs
        LOCK_PATH.write_bytes((json.dumps(lock, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        print(f"已重算 sha256：{len(docs)} 个文档（MANIFEST.lock.json）")

    print(f"规则定义 {len(definitions)} 个，引用 {len(citations)} 个，文档 {len(docs)} 个")
    if problems:
        print("校验失败：")
        for item in problems:
            print("  - " + item)
        return 1
    print("校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
