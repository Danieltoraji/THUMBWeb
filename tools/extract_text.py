# -*- coding: utf-8 -*-
"""把镜像里的 HTML 页面转成可读纯文本，便于人工查阅与整理内容清单。

用法:
    python tools/extract_text.py

输入:  HistoricalRecord/snapshots/manifest.jsonl + mirror/
输出:  HistoricalRecord/notes/pages-text/<扁平化文件名>.txt
       HistoricalRecord/notes/pages-text/index.md
       HistoricalRecord/notes/pages-text/summary.json
"""

import hashlib
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "HistoricalRecord", "snapshots")
MIRROR = os.path.join(SNAP, "mirror")
MANIFEST = os.path.join(SNAP, "manifest.jsonl")
OUT = os.path.join(ROOT, "HistoricalRecord", "notes", "pages-text")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def decode(raw: bytes):
    m = re.search(rb"charset\s*=\s*[\"']?([\w-]+)", raw[:4000], re.I)
    cs = m.group(1).decode("ascii", "ignore").lower() if m else ""
    if cs in ("gb2312", "gbk", "gb18030"):
        return raw.decode("gb18030", "replace")
    if cs in ("utf-8", "utf8"):
        return raw.decode("utf-8-sig", "replace")
    try:
        return raw.decode("gb18030")
    except UnicodeDecodeError:
        return raw.decode("utf-8", "replace")


def html_to_text(t: str) -> str:
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"<(script|style|noscript)\b.*?</\1>", "", t, flags=re.S | re.I)
    t = re.sub(r"</t[dh]>", " | ", t, flags=re.I)
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I)
    t = re.sub(r"</(p|div|tr|li|h[1-6]|table|ul|ol|form|center|blockquote|title|head|body)>",
               "\n", t, flags=re.I)
    t = re.sub(r"</?(p|div|tr|li|h[1-6]|table|ul|ol|form|center|blockquote)\b[^>]*>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    lines = [re.sub(r"[ \t\xa0]+", " ", ln).strip() for ln in t.splitlines()]
    lines = [ln for ln in lines if ln and ln not in ("|", "| |")]
    # 合并连续空行
    out = []
    for ln in lines:
        if out and ln == out[-1]:
            continue
        out.append(ln)
    return "\n".join(out)


def flat_name(path: str) -> str:
    name = path.replace("/", "__")
    if len(name) > 120:
        name = name[:100] + "_" + hashlib.sha1(path.encode()).hexdigest()[:8]
    return name + ".txt"


def main():
    os.makedirs(OUT, exist_ok=True)
    entries = []
    if os.path.exists(MANIFEST):
        for line in open(MANIFEST, "r", encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                m = json.loads(line)
            except json.JSONDecodeError:
                continue
            if m.get("ok") and m.get("mime", "").startswith("text/html"):
                entries.append(m)

    # 同一 path 只保留最新一份
    uniq = {}
    for e in entries:
        cur = uniq.get(e["path"])
        if cur is None or e["ts"] > cur["ts"]:
            uniq[e["path"]] = e
    entries = list(uniq.values())
    entries.sort(key=lambda e: e["path"])

    summary = []
    index_lines = ["# 镜像页面纯文本索引", "",
                   "> 由 `tools/extract_text.py` 生成；每个 txt 对应一个 HTML 页面。", ""]
    for e in entries:
        src = os.path.join(MIRROR, e["path"])
        if not os.path.exists(src):
            continue
        raw = open(src, "rb").read()
        text = html_to_text(decode(raw))
        name = flat_name(e["path"])
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(text)
        title = ""
        if text:
            title = text.splitlines()[0][:80]
        summary.append({"path": e["path"], "url": e["url"], "ts": e["ts"],
                        "bytes": e["bytes"], "text_chars": len(text),
                        "file": name, "first_line": title})
        index_lines.append("| `%s` | %s | %d | [%s](%s) |"
                           % (e["path"], title.replace("|", "/"), len(text), name, name))

    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    open(os.path.join(OUT, "index.md"), "w", encoding="utf-8").write("\n".join(index_lines))
    print("extracted %d pages -> %s" % (len(summary), OUT))
    total = sum(s["text_chars"] for s in summary)
    print("total text chars: %d" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
