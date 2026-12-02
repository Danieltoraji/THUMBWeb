# -*- coding: utf-8 -*-
"""从历史资料导出前端站点的数据文件。

输入:
    HistoricalRecord/snapshots/mirror/**                原始 HTML
    HistoricalRecord/notes/content-data.json            已抽取的论坛/相册结构
输出:
    site/src/data/articles.json   文章（标题/作者/日期/段落）
    site/src/data/forum.json      论坛（分类/版面/主题/统计/公告/主题正文）
    site/src/data/gallery.json    相册（分类/相册/图片/留言）
    site/src/data/site.json       站点骨架（导航/页脚/联系/登录/侧栏模块）

用法: python tools/export_site_data.py
"""

import html
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIRROR = os.path.join(ROOT, "HistoricalRecord", "snapshots", "mirror")
NOTES = os.path.join(ROOT, "HistoricalRecord", "notes")
OUT = os.path.join(ROOT, "site", "src", "data")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# ---------------------------------------------------------------- helpers

def decode(raw: bytes) -> str:
    m = re.search(rb"charset\s*=\s*[\"']?([\w-]+)", raw[:4000], re.I)
    cs = m.group(1).decode("ascii", "ignore").lower() if m else ""
    if cs in ("utf-8", "utf8"):
        return raw.decode("utf-8-sig", "replace")
    try:
        return raw.decode("gb18030")
    except UnicodeDecodeError:
        return raw.decode("utf-8", "replace")


def read(path: str) -> str:
    return decode(open(os.path.join(MIRROR, path), "rb").read())


def strip_tags(s: str) -> str:
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S | re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</(p|div|li|h[1-6]|tr|blockquote)>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\xa0]+", " ", s)
    return "\n".join(ln.strip() for ln in s.splitlines() if ln.strip())


def clean_para(p: str) -> str:
    """清理原站 JS 防爬留下的邮件占位文字。"""
    if "此邮件地址受" in p:
        if re.match(r"^Email[:：]", p):
            return "Email：thumblq@yahoo.com.cn"
        return re.sub(r"此邮件地址受.*$", "thumblq@yahoo.com.cn", p)
    return p


def paras(s: str):
    out = []
    for ln in s.splitlines():
        ln = clean_para(ln.strip())
        if not ln:
            continue
        if ln in ("返回", "下一篇 >", "< 上一篇"):
            continue
        if ln.startswith("您现在的位置") or ln in ("主菜单 |", ):
            continue
        out.append(ln)
    return out


# ---------------------------------------------------------------- 文章

def extract_articles(page_path: str):
    """从 Mambo 页面抽文章列表。"""
    raw = read(page_path)
    chunks = re.split(r'<td class="contentheading"[^>]*>', raw)
    arts = []
    for ch in chunks[1:]:
        m_title = re.match(r"(.*?)</td>", ch, re.S)
        if not m_title:
            continue
        title = html.unescape(strip_tags(m_title.group(1))).strip()
        rest = ch[m_title.end():]
        m_author = re.search(r"作者：\s*([^<\n]+)", rest)
        m_date = re.search(r'class="createdate"[^>]*>\s*([^<]+)', rest)
        if not m_date:
            continue
        body_raw = rest[m_date.end():]
        cut = body_raw.find("最近更新")
        if cut > 0:
            body_raw = body_raw[:cut]
        else:
            cut2 = body_raw.find("返回")
            if cut2 > 0:
                body_raw = body_raw[:cut2]
        body = strip_tags(body_raw)
        arts.append({
            "title": title,
            "author": html.unescape(m_author.group(1)).strip() if m_author else "",
            "date": m_date.group(1).strip(),
            "paras": paras(body),
            "source": page_path,
        })
    return arts


ARTICLE_PAGES = [
    "index.html",
    "index.php",
    "index.php__q__option%3Dcom_content%26task%3Dview%26id%3D13%26Itemid%3D6",
    "index.php__q__option%3Dcom_content%26task%3Dview%26id%3D20%26Itemid%3D9",
    "index.php__q__option%3Dcom_content%26task%3Dview%26id%3D24%26Itemid%3D32",
    "index.php__q__option%3Dcom_content%26task%3Dblogsection%26id%3D0%26Itemid%3D9",
    "index.php__q__option%3Dcom_content%26task%3Dblogcategory%26id%3D13%26Itemid%3D32",
    "index.php__q__option%3Dcom_frontpage%26Itemid%3D1%26limit%3D4%26limitstart%3D4",
]

SLUGS = {
    "清华大学军乐队简介": ("intro", "intro"),
    "10月15日活动相片": ("news-photos-1015", "news"),
    "清华军乐队队友联络会联系信息": ("news-contact-info", "news"),
    "更正会员费缴纳帐号信息：": ("news-fee-account", "news"),
    "THUMB论坛开通、相册开通": ("news-forum-open", "news"),
    "征集老照片，老队刊！": ("news-collect-photos", "news"),
    "倡议函": ("news-proposal", "news"),
    "欢迎为周乃森音乐教育基金贡献力量": ("fund-welcome", "fund"),
    "清华大学教育基金会周乃森音乐教育基金章程": ("fund-charter", "fund"),
    "倡议函 - 成立周乃森音乐教育基金": ("fund-proposal", "fund"),
    "倡议函 附一：清华大学教育基金会周乃森音乐教育基金捐款原则和方式": ("fund-proposal-a1", "fund"),
    "倡议函 附二：关于清华大学军乐队常设机构——清华大学军乐队队友联络": ("fund-proposal-a2", "fund"),
}

TITLES_FROM_TEXTS = {}  # 备用


def build_articles():
    merged = {}
    for p in ARTICLE_PAGES:
        if not os.path.exists(os.path.join(MIRROR, p)):
            continue
        for a in extract_articles(p):
            key = a["title"]
            cur = merged.get(key)
            if cur is None or sum(len(x) for x in a["paras"]) > sum(len(x) for x in cur["paras"]):
                merged[key] = a
    out = []
    for title, a in merged.items():
        slug, section = SLUGS.get(title, (None, "news"))
        if slug is None:
            slug = "misc-" + str(abs(hash(title)) % 10000)
        out.append({
            "id": slug,
            "section": section,
            "title": title,
            "author": a["author"],
            "date": a["date"],
            "paras": a["paras"],
            "source": a["source"],
        })
    order = {"intro": 0, "news": 1, "fund": 2}
    out.sort(key=lambda x: (order.get(x["section"], 9), x["date"]))
    print("articles:", len(out))
    return out


# ---------------------------------------------------------------- 论坛

def build_forum():
    data = json.load(open(os.path.join(NOTES, "content-data.json"), encoding="utf-8"))
    cats = data["forum"]["categories"]
    boards_topics = data["forum"]["boards"]

    # 从论坛首页补“最后发表”的作者/日期
    idx = read("forum/index.html")
    rows = re.split(r"<tr>", idx)
    last_info = {}
    for row in rows:
        m = re.search(r'<b><a href="[^"]*board=(\d+)\.0">(.*?)</a></b>', row, re.S)
        if not m:
            continue
        bid = m.group(1)
        d = re.search(r'(\S+月)\s+(\d+),\s+(\d{4}),\s+([0-9:]+ [ap]m)', row)
        a = re.search(r'由\s*<a href="[^"]*profile;u=\d+">([^<]+)</a>', row) \
            or re.search(r"会员: ([^\"]+)\"", row)
        last_info[bid] = {
            "date": ("%s %s, %s, %s" % d.groups()) if d else "",
            "author": a.group(1) if a else "",
        }

    board_desc = {}
    for cat in cats:
        for b in cat["boards"]:
            board_desc[b["id"]] = b["desc"]

    categories = []
    for cat in cats:
        bs = []
        for b in cat["boards"]:
            bid = b["id"]
            topics = boards_topics.get(bid, [])
            info = last_info.get(bid, {})
            last_topic = b.get("last_topic", "") or (topics[0]["subject"] if topics else "")
            bs.append({
                "id": bid,
                "name": b["name"],
                "desc": b["desc"],
                "topics": b["topics"],
                "posts": b["posts"],
                "lastTopic": last_topic,
                "lastAuthor": info.get("author", ""),
                "lastDate": info.get("date", ""),
            })
        categories.append({"name": cat["name"], "boards": bs})

    # 缺 board=3（80-89 老树皮）页面：用首页元数据占位
    if "3" not in boards_topics:
        boards_topics["3"] = []

    # 主题正文（仅 4 个主题有存档）
    topics = {
        "35": {
            "id": "35", "board": "1", "subject": "关于个人相册的上限",
            "views": 82, "date": "2006-10-11",
            "posts": [
                {"author": "Presley", "rank": "二队", "count": 49, "sig": "",
                 "title": "关于个人相册的上限", "date": "十月 11, 2006, 01:35:42 am",
                 "paras": ["俺好像传到上限了，2048K，烦请站长帮忙修改一下，来个20480K啥的：）"]},
                {"author": "muslov", "rank": "二队", "count": 50, "sig": "hiahia",
                 "title": "Re: 关于个人相册的上限", "date": "十月 11, 2006, 10:20:01 am",
                 "paras": ["收到 尽快解决"]},
                {"author": "muslov", "rank": "二队", "count": 50, "sig": "hiahia",
                 "title": "Re: 关于个人相册的上限", "date": "十月 11, 2006, 01:31:32 pm",
                 "paras": ["已经改大了，再不够的话，我们就开个公用的吧，个人的不想设这么大~~~"]},
                {"author": "Presley", "rank": "二队", "count": 49, "sig": "",
                 "title": "Re: 关于个人相册的上限", "date": "十月 11, 2006, 04:32:48 pm",
                 "paras": ["hoho，收到！"]},
                {"author": "renjia", "rank": "学员班", "count": 8, "sig": "",
                 "title": "Re: 关于个人相册的上限", "date": "十月 27, 2006, 12:38:08 am",
                 "paras": ["照片怎么上传啊？好像上传功能无法实现啊。", "我想传照片到80年代那个相册里，现在里面还是空的呢。"]},
                {"author": "muslov", "rank": "二队", "count": 50, "sig": "hiahia",
                 "title": "Re: 关于个人相册的上限", "date": "十月 29, 2006, 12:11:44 am",
                 "paras": ["那个像册是管理员管理的公共像册，你可以先建立个个人像册先上传吧，回头说一下把那张传到公共像册。或者临时给你一个权限？"]},
                {"author": "renjia", "rank": "学员班", "count": 8, "sig": "",
                 "title": "Re: 关于个人相册的上限", "date": "十一月 05, 2006, 04:12:36 pm",
                 "paras": ["我建立了个人相册，上传了一些老照片。至于哪些需要上传到公共相册由管理员决定吧。", "个人相册会有容量限制么？"]},
                {"author": "muslov", "rank": "二队", "count": 50, "sig": "hiahia",
                 "title": "Re: 关于个人相册的上限", "date": "十一月 20, 2006, 11:32:37 pm",
                 "paras": ["有限制，如有需要，可以告诉我们，进行调整"]},
            ],
        },
        "68": {
            "id": "68", "board": "3", "subject": "怎么没办法上传照片啊？",
            "views": 49, "date": "2006-10-27",
            "posts": [
                {"author": "renjia", "rank": "学员班", "count": 8, "sig": "",
                 "title": "怎么没办法上传照片啊？", "date": "十月 27, 2006, 12:30:46 am",
                 "paras": ["这个论坛不会用呢，有一些军乐队老照片想上传上来给大家分享，可是搞了半天也没找到上传的地方。",
                            "在个人资料里想贴一张自己的头像也总是失败。", "真是老树皮了！唉！"]},
                {"author": "muslov", "rank": "二队", "count": 50, "sig": "hiahia",
                 "title": "Re: 怎么没办法上传照片啊？", "date": "十月 29, 2006, 12:09:37 am",
                 "paras": ["论坛头像的问题是还没改，但发文上传照片应该是没问题的，xuxiaoo刚上传了的"]},
                {"author": "renjia", "rank": "学员班", "count": 8, "sig": "",
                 "title": "Re: 怎么没办法上传照片啊？", "date": "十一月 01, 2006, 09:50:23 pm",
                 "paras": ["我点击上面的\"T相册\"，进入“THUMB 相册”页面，再点击“上传照片”选项，但是刷新出来的却是：“目前尚未有相册可以上传图片”的提示。", "怎么回事啊？"]},
            ],
        },
        "76": {
            "id": "76", "board": "5", "subject": "为什么我的个人资料里显示我是学员班...",
            "views": 12, "date": "2006-11-18",
            "posts": [
                {"author": "angelina7107", "rank": "学员班", "count": 2, "sig": "",
                 "title": "为什么我的个人资料里显示我是学员班...", "date": "十一月 18, 2006, 11:09:13 pm",
                 "paras": ["为什么显示我是学员班阿？明明人家是一队的..."]},
                {"author": "muslov", "rank": "二队", "count": 50, "sig": "hiahia",
                 "title": "Re: 为什么我的个人资料里显示我是学员班...", "date": "十一月 20, 2006, 11:29:55 pm",
                 "paras": ["发文少，哈哈"]},
            ],
        },
        "77": {
            "id": "77", "board": "2", "subject": "足球比赛通知！",
            "views": 14, "date": "2006-11-20",
            "posts": [
                {"author": "muslov", "rank": "二队", "count": 50, "sig": "hiahia",
                 "title": "足球比赛通知！", "date": "十一月 20, 2006, 11:34:53 pm",
                 "paras": ["近期队友联络会将组织老队友与在校队员进行足球比赛。大家报名呀！！！",
                            "估计会在这周末(11.25/26)或下周末(12.2/3) 进行。大家报名可以 email 我： zhangmin94@tsinghua.edu.cn"]},
            ],
        },
    }

    forum = {
        "announcements": [
            "THUMB网站开通，论坛开通！请大家把 www.thumb.org.cn 加入收藏",
            "实名认证开始，请10月9日前注册的队友到 [个人资料] -> [账号相关设定]中填写详细个人信息。",
        ],
        "stats": {
            "members": 105, "posts": 248, "topics": 75, "categories": 2, "boards": 6,
            "online": 2, "maxOnline": "9 - 九月 18, 2006, 05:40:41 pm",
            "avgPostsDay": 3.36, "avgTopicsDay": 1.03, "avgRegDay": 1.51,
            "genderRatio": "2.4:1", "latestMember": "angelina7107",
            "topPosters": [["muslov", 50], ["Presley", 49], ["xiaozhen", 15], ["arki", 14],
                           ["xuxiaoo", 9], ["renjia", 8], ["zidoor", 6], ["颜小猪头欣", 5],
                           ["mia", 5], ["songtao", 4]],
        },
        "categories": categories,
        "boards": {
            bid: {
                "id": bid,
                "name": next((b["name"] for c in cats for b in c["boards"] if b["id"] == bid), "未知版面"),
                "desc": board_desc.get(bid, ""),
                "topics": boards_topics.get(bid, []),
            } for bid in ["1", "2", "3", "4", "5", "6"]
        },
        "topics": topics,
        "recent": [
            {"subject": "Re: 0字班的第一名", "board": "90-99级 响板", "date": "十一月 24, 2006, 09:49:21 am",
             "author": "xiamu", "lastBy": "thumblq",
             "excerpt": "夏木，陈惠晴，你们这两块老响板，多招呼几个人来这里向大家报个到啊！当年的活跃分子、抽屉、李非、兔子、王鑫狗贼、潘杰、王环宇等人，都到哪儿去了？！"},
            {"subject": "Re: 96圆号，报道！", "board": "90-99级 响板", "date": "十一月 23, 2006, 09:51:39 am",
             "author": "凌晨四点", "lastBy": "xuxiaoo",
             "excerpt": "哟！老钱来啦！你现在还在北京移动吗？现在还踢球吗？"},
            {"subject": "足球比赛通知！", "board": "军乐特快", "date": "十一月 20, 2006, 11:34:53 pm",
             "author": "muslov", "lastBy": "muslov",
             "excerpt": "近期队友联络会将组织老队友与在校队员进行足球比赛。大家报名呀！！！"},
            {"subject": "Re: 关于个人相册的上限", "board": "关于本站建设的讨论区", "date": "十一月 20, 2006, 11:32:37 pm",
             "author": "Presley", "lastBy": "muslov", "excerpt": "有限制，如有需要，可以告诉我们，进行调整"},
            {"subject": "Re: 为什么我的个人资料里显示我是学员班...", "board": "00级以后 新生代", "date": "十一月 20, 2006, 11:29:55 pm",
             "author": "angelina7107", "lastBy": "muslov", "excerpt": "发文少，哈哈"},
            {"subject": "为什么我的个人资料里显示我是学员班...", "board": "00级以后 新生代", "date": "十一月 18, 2006, 11:09:13 pm",
             "author": "angelina7107", "lastBy": "angelina7107", "excerpt": "为什么显示我是学员班阿？明明人家是一队的..."},
            {"subject": "呵呵我也来了", "board": "00级以后 新生代", "date": "十一月 18, 2006, 10:59:26 pm",
             "author": "angelina7107", "lastBy": "angelina7107", "excerpt": ""},
            {"subject": "96圆号，报道！", "board": "90-99级 响板", "date": "十一月 17, 2006, 01:10:18 am",
             "author": "凌晨四点", "lastBy": "凌晨四点",
             "excerpt": "96圆号 姓名：钱序 msn：o4memory@hotmail.com 到！"},
            {"subject": "报道报道！", "board": "军乐特快", "date": "十一月 13, 2006, 02:54:32 am",
             "author": "zhangyinna", "lastBy": "zhangyinna", "excerpt": "02级，圆号:) 冒个泡~"},
            {"subject": "【报到】2004级sax声部purplepolly", "board": "军乐特快", "date": "十一月 08, 2006, 06:47:26 pm",
             "author": "purplepolly", "lastBy": "purplepolly", "excerpt": "jinyansha~~~~"},
        ],
    }
    print("forum boards:", len(forum["boards"]), "topics total:",
          sum(len(b["topics"]) for b in forum["boards"].values()))
    return forum


# ---------------------------------------------------------------- 相册
# ---------------------------------------------------------------- 相册

def parse_cpg_thumbs(html_text: str):
    """解析 Coppermine 缩略图页：pos / 文件名 / 标题 / 查看次数。"""
    images = []
    blocks = re.split(r'<td valign="top" class="thumbnails"', html_text)
    for blk in blocks[1:]:
        m_href = re.search(r'displayimage\.php\?album=(\d+)&amp;pos=(\d+)', blk)
        m_src = re.search(r'<img src="([^"]+)"', blk)
        spans = re.findall(r'<span class="thumb_title">(.*?)</span>', blk, re.S)
        spans = [strip_tags(s) for s in spans]
        caption = spans[0] if len(spans) >= 2 else ""
        views = spans[-1] if spans else ""
        images.append({
            "pos": int(m_href.group(2)) if m_href else None,
            "file": os.path.basename(urllib.parse.unquote(m_src.group(1))) if m_src else "",
            "caption": caption,
            "views": views.replace(" 次查看", ""),
        })
    return images


def build_gallery():
    data = json.load(open(os.path.join(NOTES, "content-data.json"), encoding="utf-8"))
    images_raw = data["gallery"]["images"]

    # 已存档的 10 张缩略图（文件名兼容 thumb_ 前缀、大小写）
    thumb_dir = os.path.join(ROOT, "site", "public", "assets", "gallery", "thumbs")
    asset_names = {}
    if os.path.isdir(thumb_dir):
        for n in os.listdir(thumb_dir):
            asset_names[n.lower()] = n

    def asset_for(filename: str):
        for cand in (filename, "thumb_" + filename,
                     filename[6:] if filename.startswith("thumb_") else filename):
            if cand.lower() in asset_names:
                return asset_names[cand.lower()]
        return None

    album_meta = {
        "9": {"name": "2006.10.15活动", "count": 36, "latest": "Oct 29, 2006",
              "desc": "周乃森音乐教育基金启动仪式暨清华大学军乐队队友联络会成立仪式"},
        "10": {"name": "1980年以前的珍贵图片资料", "count": 7, "latest": "Oct 13, 2006", "desc": ""},
        "11": {"name": "1980年代的记忆", "count": 0, "latest": "", "desc": ""},
        "12": {"name": "1990年代 - 昨天的故事", "count": 45, "latest": "Oct 13, 2006", "desc": ""},
        "13": {"name": "1991年校庆百人分列式", "count": 9, "latest": "Oct 13, 2006", "desc": ""},
    }

    # 相册 9：两页（page1 + page3）合并，按 pos 去重
    raw9 = []
    for page in ("cpg/thumbnails.php__q__album%3D9",
                 "cpg/thumbnails.php__q__album%3D9%26page%3D3"):
        p = os.path.join(MIRROR, page)
        if os.path.exists(p):
            raw9 += parse_cpg_thumbs(read(page))
    seen, merged9 = set(), []
    for im in raw9:
        if im["pos"] in seen:
            continue
        seen.add(im["pos"])
        merged9.append(im)
    merged9.sort(key=lambda x: (x["pos"] is None, x["pos"]))
    albums = {}
    for aid, meta in album_meta.items():
        imgs = merged9 if aid == "9" else images_raw.get(aid, [])
        out = []
        for im in imgs:
            fn = im.get("file", "")
            if not fn or fn.endswith("spacer.gif"):
                continue
            out.append({
                "pos": im.get("pos"),
                "file": fn,
                "caption": im.get("caption", ""),
                "views": (im.get("views") or "").replace(" 次查看", "").strip(),
                "thumb": asset_for(fn),
            })
        albums[aid] = {**meta, "id": aid, "images": out}

    categories = [
        {"id": "1", "name": "活动与主题 - 最新-2006.10.15",
         "desc": "周乃森音乐教育基金启动仪式暨清华大学军乐队队友联络会成立仪式",
         "albums": [
             {"id": "9", "name": "2006.10.15活动", "count": 36, "latest": "Oct 29, 2006"},
             {"id": None, "name": "2006年90周年队庆", "count": 26, "latest": "Oct 13, 2006"},
             {"id": "12", "name": "1990年代 - 昨天的故事", "count": 45, "latest": "Oct 13, 2006"},
             {"id": "10", "name": "1980年以前的珍贵图片资料", "count": 7, "latest": "Oct 13, 2006"},
             {"id": "11", "name": "1980年代的记忆", "count": 0, "latest": ""},
             {"id": "13", "name": "1991年校庆百人分列式", "count": 9, "latest": "Oct 13, 2006"},
         ]},
        {"id": "2", "name": "队员相册", "desc": "队员个人的相册", "albums": [
            {"id": None, "owner": "Presley", "name": "Presley 的相册", "count": 25,
             "latest": "", "albums": 2},
            {"id": None, "owner": "muslov", "name": "muslov 的相册", "count": 8,
             "latest": "", "albums": 1},
            {"id": None, "owner": "renjia", "name": "renjia 的相册", "count": 8,
             "latest": "", "albums": 1},
            {"id": None, "owner": "xubin", "name": "xubin 的相册", "count": 3,
             "latest": "", "albums": 1},
            {"id": None, "owner": "arki", "name": "arki 的相册", "count": 2,
             "latest": "", "albums": 1},
            {"id": None, "owner": "muslov1", "name": "muslov1 的相册", "count": 1,
             "latest": "", "albums": 1},
            {"id": None, "owner": "xuxiaoo", "name": "xuxiaoo 的相册", "count": 1,
             "latest": "", "albums": 1},
        ]},
    ]

    comments = [
        {"image": "刘阿祺讲话", "date": "11/08/06 at 10:49", "author": "purplepolly",
         "text": "笑死我了～我怎么能错过627穿正装讲话～啊哈哈错过太多精彩事情了……"},
        {"image": "刘阿祺讲话", "date": "11/08/06 at 02:00", "author": "cat627",
         "text": "其实有不少照片，貌似就着一张是睁着眼睛的~~"},
        {"image": "84年厦门之行", "date": "11/08/06 at 01:59", "author": "cat627",
         "text": "呵呵~~有点像服务生~~~"},
        {"image": "84年厦门之行", "date": "11/06/06 at 02:30", "author": "muslov",
         "text": "哇！！！ 哪个是你呀"},
        {"image": "84年厦门之行", "date": "11/02/06 at 10:25", "author": "arki",
         "text": "服装挺不错的，让人想起了十里洋场~~"},
        {"image": "现任队员演奏铜管五重奏", "date": "10/31/06 at 09:19", "author": "arki",
         "text": "嘿！ 哈哈~~"},
        {"image": "七八十年代队友会场合影", "date": "10/31/06 at 09:14", "author": "arki",
         "text": "我们是八、九十年代地！"},
        {"image": "真正的三字班四少", "date": "10/28/06 at 16:12", "author": "muslov",
         "text": "牛"},
        {"image": "米国四少", "date": "10/27/06 at 02:15", "author": "xuxiaoo",
         "text": "这张照片名字不太合适，还是来一张我的吧！"},
        {"image": "集中班合影", "date": "10/22/06 at 13:00", "author": "fudaoyuan",
         "text": "居然有我..不容易啊,,还是面带菜色啊..."},
        {"image": "军乐队90周年队庆演出-指挥-朱老师-诙谐", "date": "10/18/06 at 17:26",
         "author": "lizaydd", "text": "朱老师~~"},
        {"image": "军乐队90周年队庆演出-指挥-张海峰", "date": "10/18/06 at 17:25",
         "author": "lizaydd", "text": "帅！有机会想参加一次他的排练~"},
    ]

    gallery = {
        "summary": {"categories": 2, "albums": 16, "images": 171, "comments": 50, "views": 4127,
                    "slogan": "用图片见证军乐队的风雨历程，用图片记录我们的军韵生活！"},
        "categories": categories,
        "albums": albums,
        "comments": comments,
        "latestUploads": [
            {"title": "建团40周年集体照", "desc": "", "date": "Nov 01, 2006",
             "thumb": asset_for("thumb_3.jpg")},
            {"title": "短号声部与周先生的合影", "desc": "这张合影现在可是珍贵版本哦。那时候周先生多有风范啊！84年哦",
             "date": "Nov 01, 2006", "thumb": None},
            {"title": "军乐小分队！", "desc": "84年的厦门之行，这帮XDJM都还记得么？",
             "date": "Nov 01, 2006", "thumb": asset_for("thumb_海上军乐小分队.jpg")},
            {"title": "84年国庆之夜的短号声部", "desc": "我现在都记不得这个时期短号声部这9个队友的名字了。",
             "date": "Nov 01, 2006", "thumb": asset_for("thumb_84年国庆之夜短号声部在广场.jpg")},
            {"title": "国庆35周年庆典时的军乐队", "desc": "参加国庆35周年庆典到天安门广场参加晚间狂欢节时的军乐队全家福。",
             "date": "Nov 01, 2006", "thumb": asset_for("thumb_84年35周年国庆时的军乐队短号声部.jpg")},
            {"title": "84年厦门之行", "desc": "86年社团南下厦门。在上海到厦门的海轮上，这支十几人组成的军乐小分队是社团海上演出的亮点哦。",
             "date": "Nov 01, 2006", "thumb": None},
            {"title": "86年的张家口军训", "desc": "应该是86年军乐队参加社团在张家口的军训。",
             "date": "Nov 01, 2006", "thumb": None},
            {"title": "88年全家福", "desc": "这张照片是军乐队第一次身着新队服在礼堂前的合影。",
             "date": "Nov 01, 2006", "thumb": asset_for("thumb_军乐队88年全家福.jpg")},
        ],
    }
    print("gallery albums captured:", len(albums), "images:",
          sum(len(a["images"]) for a in albums.values()))
    return gallery


# ---------------------------------------------------------------- 站点骨架

def build_site():
    return {
        "title": "清华大学军乐队队友的家",
        "shortTitle": "THUMB",
        "slogan": "军乐队永远大旗不倒！",
        "copyright": "清华大学军乐队队友联络会 版权所有",
        "date": "2006-11-24",
        "nav": [
            {"text": "首页", "route": "/"},
            {"text": "军乐队介绍", "route": "/intro"},
            {"text": "THUMB新闻", "route": "/news"},
            {"text": "乐队指挥", "route": "/conductors"},
            {"text": "THUMB论坛", "route": "/forum"},
            {"text": "精彩相册", "route": "/gallery"},
            {"text": "周乃森音乐教育基金", "route": "/fund"},
            {"text": "新队友登记注册", "route": "/register"},
            {"text": "搜索", "route": "/search"},
        ],
        "toolbar": [
            {"text": "设为首页", "href": "#"},
            {"text": "联系我们", "href": "#/contact"},
            {"text": "加入收藏", "href": "#"},
        ],
        "sidebar": {
            "fundPromo": "了解基金详细信息，为基金捐款，请进入>>",
            "online": "现在有 3 位访客 在线",
            "counter": ["0", "3", "1", "2"],
            "rss": [
                {"label": "RSS 0.91", "icon": "assets/mambo/rss091.gif"},
                {"label": "RSS 1.0", "icon": "assets/mambo/rss10.gif"},
                {"label": "RSS 2.0", "icon": "assets/mambo/rss20.gif"},
                {"label": "ATOM 0.3", "icon": "assets/mambo/atom03.gif"},
                {"label": "OPML", "icon": "assets/placeholders/opml.png"},
            ],
        },
        "login": {
            "username": "用户名", "password": "密码", "remember": "记住我",
            "submit": "登录", "forgot": "忘记密码",
        },
        "contact": {
            "title": "关于我们",
            "name": "清华大学学生艺术团军乐队",
            "org": "集中班",
            "address": ["北京市海淀区清华园", "北京", "中国", "100084"],
            "phone": "86 13146087227",
            "welcome": "欢迎大家联系我们",
        },
        "fund": {
            "promo": "了解基金详细信息，为基金捐款，请进入>>",
        },
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    articles = build_articles()
    forum = build_forum()
    gallery = build_gallery()
    site = build_site()
    for name, obj in [("articles", articles), ("forum", forum),
                      ("gallery", gallery), ("site", site)]:
        with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
        print("written", name + ".json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
