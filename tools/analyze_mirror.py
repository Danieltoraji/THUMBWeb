# -*- coding: utf-8 -*-
"""分析已镜像的老站：页面清单、外链、以及「被引用但没存档」的缺失资源。

用法:
    python tools/analyze_mirror.py

输入:
    HistoricalRecord/snapshots/manifest.jsonl
    HistoricalRecord/snapshots/cdx/wayback-cdx-2006.json
    HistoricalRecord/snapshots/mirror/**

输出:
    HistoricalRecord/notes/site-map-2006.md          页面清单（标题/大小/时间戳/编码）
    HistoricalRecord/notes/missing-resources.md      缺失资源清单
    HistoricalRecord/snapshots/mirror-analysis.json  机器可读结果
"""

import html
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "HistoricalRecord", "snapshots")
MIRROR = os.path.join(SNAP, "mirror")
MANIFEST = os.path.join(SNAP, "manifest.jsonl")
CDX = os.path.join(SNAP, "cdx", "wayback-cdx-2006.json")
NOTES = os.path.join(ROOT, "HistoricalRecord", "notes")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HOST = "www.thumb.org.cn:8081"
REF_RE = re.compile(r"""(?:href|src|background|action)\s*=\s*["']([^"']+)["']""", re.I)
CSS_URL_RE = re.compile(r"""url\(\s*['"]?([^'")]+)['"]?\s*\)""", re.I)
LINK_EXT = (".css", ".js", ".gif", ".jpg", ".jpeg", ".png", ".ico", ".swf", ".bmp")
SKIP_PREFIX = ("javascript:", "mailto:", "#", "data:")


def decode_html(raw: bytes):
    """返回 (text, charset)。老站主体 gb2312，相册页是 utf-8。"""
    m = re.search(rb"charset\s*=\s*[\"']?([\w-]+)", raw[:4000], re.I)
    cs = m.group(1).decode("ascii", "ignore").lower() if m else ""
    if cs in ("gb2312", "gbk", "gb18030"):
        return raw.decode("gb18030", "replace"), "gb18030"
    if cs in ("utf-8", "utf8"):
        return raw.decode("utf-8", "replace"), "utf-8"
    # 没声明：先试 gb18030（老站默认），不行再 utf-8
    try:
        return raw.decode("gb18030"), "gb18030"
    except UnicodeDecodeError:
        return raw.decode("utf-8", "replace"), "utf-8"


def classify(ref: str) -> str:
    low = ref.lower().split("?")[0]
    if low.endswith(LINK_EXT):
        return "asset"
    return "page"


def norm(base: str, ref: str):
    """把页面里的引用规范化成绝对 URL；返回 (url, is_internal)。"""
    ref = html.unescape(ref.strip())
    if not ref or ref.lower().startswith(SKIP_PREFIX):
        return None, False
    url = urllib.parse.urljoin(base, ref)
    parts = urllib.parse.urlsplit(url)
    if parts.hostname and parts.hostname.endswith("thumb.org.cn"):
        port = parts.port
        host = parts.hostname + (":%d" % port if port else "")
        internal = host == HOST
        return urllib.parse.urlunsplit(("http", host, parts.path, parts.query, "")), internal
    if not parts.scheme and not parts.netloc:
        return urllib.parse.urlunsplit(("http", HOST, parts.path, parts.query, "")), True
    return url, False


def load_manifest():
    entries = []
    if not os.path.exists(MANIFEST):
        return entries
    with open(MANIFEST, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                m = json.loads(line)
            except json.JSONDecodeError:
                continue
            if m.get("ok"):
                entries.append(m)
    return entries


def load_archived():
    """CDX 里所有出现过的原始 URL（去重）。"""
    urls = set()
    if not os.path.exists(CDX):
        return urls
    rows = json.load(open(CDX, "r", encoding="utf-8"))
    header = rows[0]
    for row in rows[1:]:
        rec = dict(zip(header, row))
        urls.add(rec["original"].replace("&amp;", "&"))
    return urls


def main():
    entries = load_manifest()
    archived = load_archived()
    archived_norm = {u.rstrip("/") or u for u in archived}
    print("manifest ok=%d, cdx archived=%d" % (len(entries), len(archived)))

    pages = []
    refs = {}       # url -> {"by": set(page), "type": ...}
    externals = {}
    charsets = {}

    for e in entries:
        path = os.path.join(MIRROR, e["path"])
        if not os.path.exists(path):
            print("  missing local file:", e["path"])
            continue
        mime = e.get("mime", "")
        if not mime.startswith("text/html"):
            continue
        raw = open(path, "rb").read()
        text, cs = decode_html(raw)
        title = ""
        m = re.search(r"<title[^>]*>(.*?)</title>", text, re.S | re.I)
        if m:
            title = re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()
        pages.append({"path": e["path"], "url": e["url"], "ts": e["ts"],
                      "bytes": e["bytes"], "charset": cs, "title": title})
        charsets[cs] = charsets.get(cs, 0) + 1

        seen = set()
        for ref in REF_RE.findall(text):
            url, internal = norm(e["url"], ref)
            if not url or url in seen:
                continue
            seen.add(url)
            if internal:
                rec = refs.setdefault(url, {"by": set(), "type": classify(url)})
                rec["by"].add(e["path"])
            else:
                externals[url.split("/")[2] if "://" in url else url] = \
                    externals.get(url.split("/")[2] if "://" in url else url, 0) + 1
        for ref in CSS_URL_RE.findall(text):
            url, internal = norm(e["url"], ref)
            if not url:
                continue
            if internal:
                refs.setdefault(url, {"by": set(), "type": "asset"})["by"].add(e["path"])

    missing = []
    present = set()
    for e in entries:
        present.add(e["url"])

    for url, rec in sorted(refs.items()):
        if url in present:
            continue
        # CDX 里可能有但没抓到（失败/跳转），也算缺失
        if url in archived:
            missing.append({"url": url, "type": rec["type"], "status": "in-cdx-not-fetched",
                            "by": sorted(rec["by"])[:5], "n": len(rec["by"])})
        else:
            missing.append({"url": url, "type": rec["type"], "status": "not-archived",
                            "by": sorted(rec["by"])[:5], "n": len(rec["by"])})

    # ---------------- markdown
    os.makedirs(NOTES, exist_ok=True)
    # 同一路径可能对应多个 URL（如 cpg/ 与 cpg/?），只保留最新一份
    uniq_pages = {}
    for p in pages:
        cur = uniq_pages.get(p["path"])
        if cur is None or p["ts"] > cur["ts"]:
            uniq_pages[p["path"]] = p
    pages = list(uniq_pages.values())

    lines = ["# 老站页面清单（2006 真站窗口）", "",
             "> 由 `tools/analyze_mirror.py` 从已镜像文件自动生成。",
             "> 标题/编码从原始字节解码得到；时间戳是该 URL 采用的那次 Wayback 抓取。", "",
             "## 页面（%d）" % len(pages), "",
             "| # | 路径 | 标题 | 编码 | 大小 | 快照时间 |",
             "| - | --- | --- | --- | --- | --- |"]
    for i, p in enumerate(sorted(pages, key=lambda x: x["path"]), 1):
        lines.append("| %d | `%s` | %s | %s | %s | %s |"
                     % (i, p["path"], p["title"].replace("|", "/")[:80] or "-",
                        p["charset"], p["bytes"], p["ts"]))
    lines += ["", "## 按区域统计", "", "| 区域 | 文件数 | 字节 |", "| --- | --- | --- |"]
    areas = {}
    for e in entries:
        a = e.get("area", "?")
        areas.setdefault(a, [0, 0])
        areas[a][0] += 1
        areas[a][1] += e["bytes"]
    for a, (n, b) in sorted(areas.items()):
        lines.append("| %s | %d | %d |" % (a, n, b))
    lines += ["", "## 编码分布", ""]
    for cs, n in sorted(charsets.items(), key=lambda x: -x[1]):
        lines.append("- %s: %d 个页面" % (cs, n))
    lines += ["", "## 外部引用（前 30 个域名）", "", "| 域名 | 次数 |", "| --- | --- |"]
    for d, n in sorted(externals.items(), key=lambda x: -x[1])[:30]:
        lines.append("| %s | %d |" % (d, n))
    open(os.path.join(NOTES, "site-map-2006.md"), "w", encoding="utf-8").write("\n".join(lines))

    # ---------------- missing
    def miss_class(url: str) -> str:
        low = url.lower()
        if "/cpg/albums/" in low:
            return "相册缩略图" if "thumb_" in low.rsplit("/", 1)[-1] else "相册原图"
        if "avatar" in low:
            return "论坛头像"
        if "/forum/themes/" in low:
            return "论坛主题资源"
        if "templates/" in low:
            return "模板资源"
        if "/conductors/" in low:
            return "乐队指挥页"
        if low.endswith(".css"):
            return "CSS"
        if low.endswith(".js"):
            return "JS"
        return "其他页面/资源"

    groups = {}
    for m in missing:
        groups.setdefault(miss_class(m["url"]), []).append(m)

    by_type = {}
    for m in missing:
        by_type.setdefault(m["type"], []).append(m)
    ml = ["# 缺失资源清单", "",
          "> 页面引用了、但 Wayback 没存档（或抓取失败）的资源。按类型分组。", "",
          "总计 **%d** 项缺失。说明：老站当年引用的相册原图、头像等从未被爬虫抓到，"
          "属于**结构性缺失**，阶段 3 用占位符处理。" % len(missing), "",
          "## 分类统计", "", "| 类别 | 数量 |", "| --- | --- |"]
    for k, v in sorted(groups.items(), key=lambda x: -len(x[1])):
        ml.append("| %s | %d |" % (k, len(v)))
    ml.append("")
    for t in ("asset", "page"):
        items = by_type.get(t, [])
        ml.append("## %s（%d 项）" % ("静态资源（图片/CSS/JS）" if t == "asset" else "页面", len(items)))
        ml.append("")
        for m in items[:120]:
            ml.append("- `%s` — %s，被 %d 个页面引用（如 `%s`）"
                      % (m["url"], "CDX 有但没抓到" if m["status"] == "in-cdx-not-fetched" else "未存档",
                         m["n"], m["by"][0] if m["by"] else "-"))
        if len(items) > 120:
            ml.append("- …… 其余 %d 项见 JSON" % (len(items) - 120))
        ml.append("")
    open(os.path.join(NOTES, "missing-resources.md"), "w", encoding="utf-8").write("\n".join(ml))

    # ---------------- json
    result = {"pages": pages, "missing": missing,
              "charsets": charsets, "areas": areas,
              "external_domains": externals}
    with open(os.path.join(SNAP, "mirror-analysis.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("HTML pages:", len(pages))
    print("charsets:", charsets)
    print("internal refs:", len(refs), " missing:", len(missing))
    print("external domains:", len(externals))
    for m in missing[:15]:
        print("  MISSING", m["type"], m["url"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
