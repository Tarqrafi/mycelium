#!/usr/bin/env python3
"""bootstrap.py 的行为回归测试（只用标准库）。

用法：
  python tools/test_bootstrap.py        Windows
  python3 tools/test_bootstrap.py       macOS

全部在系统临时目录里进行，不触碰真实工作区。退出码 0 = 全部通过。
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KB = Path(__file__).resolve().parent.parent
ROOT = KB
BOOT = KB / "tools" / "bootstrap.py"
VERIFY = KB / "tools" / "verify.py"
PY = sys.executable
FAILS = []


def check(name, condition, detail=""):
    print(("PASS " if condition else "FAIL ") + name + (("  << " + detail) if detail and not condition else ""))
    if not condition:
        FAILS.append(name)


def boot(target, *extra):
    return subprocess.run([PY, str(BOOT), "--target", str(target), *extra]).returncode


def verify_rc(kb_dir):
    return subprocess.run([PY, str(kb_dir / "tools" / "verify.py")], stdout=subprocess.DEVNULL).returncode


def main():
    version = (KB / "VERSION").read_text(encoding="utf-8").strip()
    base = Path(tempfile.mkdtemp(prefix="bootstrap_test_"))

    # T1 新建 + 幂等
    t1 = base / "t1"; t1.mkdir()
    check("T1 返回 0", boot(t1) == 0)
    text = (t1 / "AGENTS.md").read_text(encoding="utf-8")
    check("T1 写入标记块", "<!-- BEGIN dsh-shared:shared-entry v" in text and "<!-- END dsh-shared:shared-entry -->" in text)
    check("T1 版本来自 VERSION", version in text)
    first = (t1 / "AGENTS.md").read_bytes()
    check("T1 第二次幂等", boot(t1) == 0 and (t1 / "AGENTS.md").read_bytes() == first)

    # T2 自有内容逐字保留
    t2 = base / "t2"; t2.mkdir()
    own = "# 本项目规则\n\n- 用 X\n- 用 Y\n"
    (t2 / "AGENTS.md").write_text(own, encoding="utf-8", newline="\n")
    boot(t2)
    after = (t2 / "AGENTS.md").read_text(encoding="utf-8")
    check("T2 块在顶部", after.startswith("<!-- BEGIN dsh-shared"))
    check("T2 空行分隔", "\n\n# 本项目规则" in after)
    check("T2 自有内容保留", after.endswith(own))

    # T3 YAML frontmatter 之后插入
    t3 = base / "t3"; t3.mkdir()
    front = "---\ntitle: x\n---\n# 标题\n内容\n"
    (t3 / "AGENTS.md").write_text(front, encoding="utf-8", newline="\n")
    boot(t3)
    a3 = (t3 / "AGENTS.md").read_text(encoding="utf-8")
    check("T3 frontmatter 在最前", a3.startswith("---\ntitle: x\n---\n"))
    check("T3 块紧随其后", "---\n<!-- BEGIN" in a3)
    check("T3 正文保留", a3.endswith("# 标题\n内容\n"))

    # T4 旧版本块原地替换
    t4 = base / "t4"; t4.mkdir()
    boot(t4)
    p4 = t4 / "AGENTS.md"
    p4.write_text(p4.read_text(encoding="utf-8").replace(version, "v1900", 1).replace("入口：", "入口（旧）："), encoding="utf-8", newline="\n")
    boot(t4)
    new = p4.read_text(encoding="utf-8")
    check("T4 旧块被替换", "v1900" not in new and "（旧）" not in new and new.count("BEGIN dsh-shared") == 1)

    # T5 opt-out
    t5 = base / "t5"; t5.mkdir()
    (t5 / ".dsh-no-bootstrap").write_text("")
    check("T5 opt-out 跳过", boot(t5) == 0 and not (t5 / "AGENTS.md").exists())

    # T6 默认工作区跳过
    check("T6 默认工作区跳过", subprocess.run([PY, str(BOOT), "--target", str(ROOT)]).returncode == 0)

    # T7 CRLF 保持
    t7 = base / "t7"; t7.mkdir()
    crlf = "# 规则\r\n\r\n- A\r\n"
    (t7 / "AGENTS.md").write_bytes(crlf.encode("utf-8"))
    boot(t7)
    raw = (t7 / "AGENTS.md").read_bytes()
    check("T7 无孤立 LF", b"\n" not in raw.replace(b"\r\n", b""))
    check("T7 原内容保留", raw.endswith(crlf.encode("utf-8")))

    # T8 dry-run
    t8 = base / "t8"; t8.mkdir()
    check("T8 dry-run 不落盘", boot(t8, "--dry-run") == 0 and not (t8 / "AGENTS.md").exists())

    # T9 占位符替换为本机绝对路径
    t9 = base / "t9"; t9.mkdir()
    boot(t9)
    a9 = (t9 / "AGENTS.md").read_text(encoding="utf-8")
    check("T9 含本机绝对根", str(ROOT) in a9)
    check("T9 占位符已替换", "@KB_ROOT@" not in a9)

    # T10 模板本身不被改写
    check("T10 模板保留占位符", "@KB_ROOT@" in (KB / "snippets" / "project-AGENTS.md").read_text(encoding="utf-8"))

    # T11 模板硬编码绝对路径 → verify 拒绝
    kb2 = base / "kb_snippet"
    shutil.copytree(KB, kb2, ignore=shutil.ignore_patterns("tools","local","mirror","lab","tasks","tmp","$inbox","$output","sync",".git","share"))
    shutil.copytree(ROOT / "tools", kb2 / "tools")
    shutil.copy(ROOT / "AGENTS.md", kb2 / "AGENTS.md")
    sp = kb2 / "snippets" / "project-AGENTS.md"
    sp.write_text(sp.read_text(encoding="utf-8").replace("@KB_ROOT@", "C:" + chr(92) + "hard" + chr(92) + "coded"), encoding="utf-8", newline="\n")
    check("T11 模板硬编码被拒", verify_rc(kb2) == 1)

    # T12 入口文件硬编码绝对路径 → verify 拒绝
    kb3 = base / "kb_entry"
    shutil.copytree(KB, kb3, ignore=shutil.ignore_patterns("tools","local","mirror","lab","tasks","tmp","$inbox","$output","sync",".git","share"))
    shutil.copytree(ROOT / "tools", kb3 / "tools")
    entry = kb3 / "AGENTS.md"
    entry.write_bytes((ROOT / "AGENTS.md").read_bytes())
    entry.write_text("根：`C:" + chr(92) + "hard" + chr(92) + "coded`\n" + entry.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    check("T12 入口硬编码被拒", verify_rc(kb3) == 1)

    # T13 默认工作区跳过（KB 自身）
    check("T13 默认工作区跳过", subprocess.run([PY, str(BOOT), "--target", str(KB)]).returncode == 0)

    # T14 BOM 保留且只有一个
    t14 = base / "t14"; t14.mkdir()
    p14 = t14 / "AGENTS.md"
    p14.write_bytes(b"\xef\xbb\xbf" + "# 规则\n".encode("utf-8"))
    boot(t14)
    raw14 = p14.read_bytes()
    check("T14 BOM 保留", raw14.startswith(b"\xef\xbb\xbf") and raw14.count(b"\xef\xbb\xbf") == 1)
    check("T14 内容保留", raw14.decode("utf-8-sig").endswith("# 规则\n"))

    # T15 缺省用 cwd
    t15 = base / "t15"; t15.mkdir()
    subprocess.run([PY, str(BOOT)], cwd=t15)
    check("T15 cwd 作为目标", (t15 / "AGENTS.md").is_file())

    shutil.rmtree(base, ignore_errors=True)
    print(f"FAILS: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
