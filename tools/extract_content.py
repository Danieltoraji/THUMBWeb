# -*- coding: utf-8 -*-
"""从镜像 HTML 中抽取结构化内容（文章、论坛版面/主题、相册/图片），供阶段 3 复刻取用。

用法:
    python tools/extract_content.py

输出:
    HistoricalRecord/notes/content-data.json   结构化内容
    （content-inventory.md 由人根据它 + pages-text 整理）
"""

import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "HistoricalRecord", "snapshots")
MIRROR = os.path.join(SNAP, "mirror")
MANIFEST = os.path.join(SNAP, "manifest.jsonl")
OUT = os.path.join(ROOT, "HistoricalRecord", "notes", "content-data.json")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def decode(raw: bytes) -> str:
    m = re.search(rb"charset\s*=\s*[\"']?([\w-]+)", raw[:4000], re.I)
    cs = m.group(1).decode("ascii", "ignore").lower() if m else ""
    if cs in ("utf-8", "utf8"):
        return raw.decode("utf-8-sig", "replace")
    if cs in ("gb2312", "gbk", "gb18030"):
        return raw.decode("gb18030", "replace")
    try:
        return raw.decode("gb18030")
    except UnicodeDecodeError:
        return raw.decode("utf-8", "replace")


def clean(s: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\xa0]+", " ", s)
    return "\n".join(ln.strip() for ln in s.splitlines() if ln.strip())


def load_pages():
    """path -> (html, url, ts)，同一 path 取最新。"""
    pages = {}
    for line in open(MANIFEST, "r", encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            m = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not m.get("ok") or not m.get("mime", "").startswith("text/html"):
            continue
        cur = pages.get(m["path"])
        if cur is None or m["ts"] > cur["ts"]:
            pages[m["path"]] = m
    return pages


# ---------------------------------------------------------------- Mambo

def parse_mambo(html_text: str):
    """从 Mambo 页面里抽文章：标题 / 作者 / 日期 / 正文。"""
    articles = []
    chunks = re.split(r'<td class="contentheading"[^>]*>', html_text)
    for ch in chunks[1:]:
        m_title = re.match(r"(.*?)</td>", ch, re.S)
        if not m_title:
            continue
        title = clean(m_title.group(1))
        rest = ch[m_title.end():]
        m_author = re.search(r"作者：\s*([^<\n]+)", rest)
        m_date = re.search(r'class="createdate"[^>]*>\s*([^<]+)', rest)
        # 正文：createdate 之后到 modifydate 或 '最近更新'
        body = ""
        m_body = re.search(r'class="createdate"[^>]*>[^<]*</td>\s*</tr>(.*?)(?:class="modifydate"|最近更新)',
                           rest, re.S)
        if m_body:
            body = clean(m_body.group(1))
        articles.append({
            "title": title,
            "author": clean(m_author.group(1)) if m_author else "",
            "date": clean(m_date.group(1)) if m_date else "",
            "body": body.strip(),
        })
    return articles


# ---------------------------------------------------------------- Forum

def parse_forum_index(html_text: str):
    categories = []
    # 按板块行拆分
    rows = re.split(r"<tr>", html_text)
    current = None
    for row in rows:
        m_cat = re.search(r'class="catbg"[^>]*>\s*<a name="\d+"[^>]*>(.*?)</a>', row, re.S)
        if m_cat:
            current = {"name": clean(m_cat.group(1)), "boards": []}
            categories.append(current)
            continue
        m_board = re.search(r'<b><a href="[^"]*board=(\d+)\.0">(.*?)</a></b><br />\s*(.*?)(?:<i|<br|</td>)',
                            row, re.S)
        if m_board and current is not None:
            desc = clean(m_board.group(3))
            nums = re.findall(r'width="6%">\s*(\d+)\s*</td>', row)
            m_last = re.search(r'(\d+月|十一月)[^<]*<br />\s*在 <a href="[^"]*topic=[^"]*"[^>]*title="([^"]*)"', row)
            current["boards"].append({
                "id": m_board.group(1),
                "name": clean(m_board.group(2)),
                "desc": desc,
                "topics": int(nums[0]) if len(nums) > 0 else None,
                "posts": int(nums[1]) if len(nums) > 1 else None,
                "last_topic": html.unescape(m_last.group(2)) if m_last else "",
                "url": "index.php?board=%s.0" % m_board.group(1),
            })
    return categories


def parse_forum_board(html_text: str):
    topics = []
    for row in re.split(r"<tr>", html_text):
        m_t = re.search(r'index\.php\?topic=(\d+)\.0">(.*?)</a>', row, re.S)
        if not m_t:
            continue
        m_author = re.search(r'会员: ([^"]+)"', row)
        nums = re.findall(r'width="4%" align="center">\s*(\d+)\s*</td>', row)
        m_last = re.search(r'smalltext">\s*([^<]+)<br />', row)
        topics.append({
            "id": m_t.group(1),
            "subject": clean(m_t.group(2)),
            "author": m_author.group(1) if m_author else "",
            "replies": int(nums[0]) if len(nums) > 0 else None,
            "views": int(nums[1]) if len(nums) > 1 else None,
            "last": clean(m_last.group(1)) if m_last else "",
        })
    return topics


def parse_forum_recent(html_text: str):
    """action=recent 页：标题 / 版面 / 作者 / 时间 / 摘要。"""
    items = []
    for m in re.finditer(r'<td class="windowbg"[^>]*>\s*<a href="[^"]*topic=(\d+)\.0">(.*?)</a>.*?'
                         r'<td class="windowbg2"[^>]*>(.*?)</td>', html_text, re.S):
        pass
    # 用更简单的方式：按分隔符切
    parts = re.split(r'<td class="windowbg"[^>]*>\s*<a href="[^"]*topic=(\d+)\.0">', html_text)
    for i in range(1, len(parts), 2):
        tid = parts[i]
        seg = parts[i + 1] if i + 1 < len(parts) else ""
        m_subj = re.match(r"(.*?)</a>", seg, re.S)
        body = seg[:2000]
        items.append({"id": tid, "subject": clean(m_subj.group(1)) if m_subj else "",
                      "snippet": clean(body)[:400]})
    return items


# ---------------------------------------------------------------- Gallery

def parse_cpg_thumbnails(html_text: str):
    """从缩略图页抽：pos / 文件名 / 标题 / 查看次数。"""
    images = []
    blocks = re.split(r'<td valign="top" class="thumbnails"', html_text)
    for blk in blocks[1:]:
        m_href = re.search(r'displayimage\.php\?album=(\d+)&amp;pos=(\d+)', blk)
        m_src = re.search(r'<img src="([^"]+)"', blk)
        m_alt = re.search(r'alt="([^"]*)"', blk)
        spans = re.findall(r'<span class="thumb_title">(.*?)</span>', blk, re.S)
        spans = [clean(s) for s in spans]
        caption = ""
        views = ""
        if len(spans) >= 2:
            caption, views = spans[0], spans[1]
        elif spans:
            views = spans[0]
        images.append({
            "pos": int(m_href.group(2)) if m_href else None,
            "file": m_src.group(1) if m_src else "",
            "alt": html.unescape(m_alt.group(1)) if m_alt else "",
            "caption": caption,
            "views": views,
            "href": "displayimage.php?album=%s&pos=%s" % (m_href.group(1), m_href.group(2)) if m_href else "",
        })
    return images


def main():
    pages = load_pages()
    data = {"mambo_articles": [], "forum": {}, "gallery": {}, "source": {}}

    # ---- Mambo 文章（所有 Mambo 页面）
    for path, rec in sorted(pages.items()):
        if "index.php" in path or path == "index.html":
            text = decode(open(os.path.join(MIRROR, path), "rb").read())
            if "contentheading" not in text:
                continue
            arts = parse_mambo(text)
            if arts:
                data["mambo_articles"].append({"path": path, "url": rec["url"], "articles": arts})

    # ---- 论坛
    forum_index = pages.get("forum/index.html") or pages.get("forum/index.php")
    if forum_index:
        text = decode(open(os.path.join(MIRROR, forum_index["path"]), "rb").read())
        data["forum"]["categories"] = parse_forum_index(text)
    boards = {}
    for path, rec in pages.items():
        m = re.search(r"forum/index\.php__q__board%3D(\d+)\.0", path)
        if m:
            text = decode(open(os.path.join(MIRROR, path), "rb").read())
            boards[m.group(1)] = parse_forum_board(text)
    data["forum"]["boards"] = boards
    recent = pages.get("forum/index.php__q__action%3Drecent")
    if recent:
        text = decode(open(os.path.join(MIRROR, recent["path"]), "rb").read())
        data["forum"]["recent"] = parse_forum_recent(text)

    # ---- 相册
    albums = {}
    images = {}
    for path, rec in pages.items():
        m = re.search(r"cpg/thumbnails\.php__q__album%3D(\d+)", path)
        if m:
            text = decode(open(os.path.join(MIRROR, path), "rb").read())
            images[m.group(1)] = parse_cpg_thumbnails(text)
            mt = re.search(r"<title[^>]*>(.*?)</title>", text, re.S)
            albums[m.group(1)] = clean(mt.group(1)) if mt else ""
    data["gallery"]["albums"] = albums
    data["gallery"]["images"] = images

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    n_art = sum(len(g["articles"]) for g in data["mambo_articles"])
    n_boards = sum(len(c["boards"]) for c in data["forum"].get("categories", []))
    n_topics = sum(len(v) for v in data["forum"].get("boards", {}).values())
    n_imgs = sum(len(v) for v in images.values())
    print("mambo pages with articles: %d, articles: %d" % (len(data["mambo_articles"]), n_art))
    print("forum categories: %d, boards: %d, topics parsed: %d"
          % (len(data["forum"].get("categories", [])), n_boards, n_topics))
    print("gallery albums: %d, images: %d" % (len(albums), n_imgs))
    print("written:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
