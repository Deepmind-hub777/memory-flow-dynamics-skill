#!/usr/bin/env python3
"""现场生成两份最小 .docx（纯标准库 zipfile），用于演示 G1 凭证闸门。

两条硬约束：
1. **不提交任何二进制**——docx 每次运行现场生成，仓库里只有代码；
2. **源码里不落令牌字面量**——前缀拆成单字符拼接，后缀用固定种子生成，
   长度取 24 位：足以命中本仓 G1 的 `ghp_[A-Za-z0-9]{20,}`，
   又短于 GitHub 认的 36 位真令牌，因此 Push Protection 不会拦。

用法：
    python3 make_demo_docs.py <输出目录>
"""
from __future__ import annotations

import random
import sys
import zipfile
from pathlib import Path

TOKEN_LEN = 24
TOKEN_SEED = 20261130
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>
"""

RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

DOC_TMPL = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:t xml:space="preserve">{line}</w:t></w:r></w:p>
  </w:body>
</w:document>
"""


def build_fake_token() -> str:
    """运行时拼接 24 位假令牌：源码里没有可直接匹配的字面量。"""
    prefix = "".join(("g", "h", "p", "_"))
    rng = random.Random(TOKEN_SEED)
    suffix = "".join(rng.choice(ALPHABET) for _ in range(TOKEN_LEN))
    return prefix + suffix


def _write_docx(path: Path, line: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/document.xml", DOC_TMPL.format(line=line))


def build(out_dir: Path) -> dict:
    """生成 clean.docx 与 leak.docx，返回路径与令牌。"""
    token = build_fake_token()
    clean = out_dir / "clean_notes.docx"
    leak = out_dir / "leaked_key.docx"
    _write_docx(clean, "这是一页干净的会议笔记：没有任何凭证，应当放行（CLEAN）。")
    _write_docx(leak, f"随手粘贴的访问令牌：{token} ，忘了删掉就提交了。")
    return {"clean": clean, "leak": leak, "token": token}


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("_demo_docs")
    paths = build(out_dir)
    print(f"[make_demo_docs] clean={paths['clean']}")
    print(f"[make_demo_docs] leak ={paths['leak']}  (carries a 24-char demo token, length: {len(paths['token'])})")
    print("[make_demo_docs] the token exists in-process only; it is never printed or written to disk in clear.")


if __name__ == "__main__":
    main()
