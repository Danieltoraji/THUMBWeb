# -*- coding: utf-8 -*-
"""准备前端站点静态资源：从镜像复制可用图片 + 为缺失资源生成占位图。

用法: python tools/build_assets.py

输出: site/public/assets/
    mambo/rss091.gif … printButton.png, favicon.ico   主站 RSS 图标
    forum/icons/*.gif                                  论坛中文按钮
    gallery/thumbs/*.jpg|JPG                           已存档的 10 张相册缩略图
    gallery/orange_carret.gif                          相册黄色小箭头
    placeholders/*.png                                 缺失资源占位图（logo/banner/thumb/photo…）
"""

import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIRROR = os.path.join(ROOT, "HistoricalRecord", "snapshots", "mirror")
PUB = os.path.join(ROOT, "site", "public", "assets")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def ensure(*parts):
    p = os.path.join(PUB, *parts)
    os.makedirs(p, exist_ok=True)
    return p


def copy(src_rel, dst_dir, name=None):
    src = os.path.join(MIRROR, src_rel)
    if not os.path.exists(src):
        print("  MISSING SOURCE:", src_rel)
        return False
    dst = os.path.join(dst_dir, name or os.path.basename(src_rel))
    shutil.copyfile(src, dst)
    return True


def font(size):
    for p in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def placeholder(path, w, h, label, bg="#f2f2f2", fg="#9a9a9a"):
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline="#c8c8c8")
    # 对角虚线，一眼看出是占位
    step = 12
    for x in range(0, w + h, step * 2):
        d.line([(x, 0), (x - h, h)], fill="#e2e2e2")
    f = font(max(10, min(18, w // 20 if w > 120 else 11)))
    try:
        tw = d.textlength(label, font=f)
    except Exception:
        tw = len(label) * 6
    d.text(((w - tw) / 2, (h - 14) / 2), label, fill=fg, font=f)
    img.save(path)


def main():
    # ---------- 主站图标
    d = ensure("mambo")
    for f in ["images/M_images/rss091.gif", "images/M_images/rss10.gif",
              "images/M_images/rss20.gif", "images/M_images/atom03.gif",
              "images/M_images/printButton.png", "images/favicon.ico"]:
        copy(f, d)

    # ---------- 论坛按钮（中文图）
    d = ensure("forum", "icons")
    for f in ["chinese-simplified/thumbhome.gif", "chinese-simplified/album.gif",
              "chinese-simplified/home.gif", "chinese-simplified/help.gif",
              "chinese-simplified/search.gif", "chinese-simplified/login.gif",
              "chinese-simplified/register.gif"]:
        copy("forum/Themes/classic/images/" + f, d, os.path.basename(f))
    copy("forum/Themes/classic/images/off.gif", d)
    copy("forum/Themes/classic/images/icons/linktree_side.gif", d)

    # ---------- 相册
    d = ensure("gallery", "thumbs")
    base = "cpg/albums/userpics"
    copied = 0
    for uid in os.listdir(os.path.join(MIRROR, base)):
        p = os.path.join(MIRROR, base, uid)
        if not os.path.isdir(p):
            continue
        for f in os.listdir(p):
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                shutil.copyfile(os.path.join(p, f), os.path.join(d, f))
                copied += 1
    print("gallery thumbs copied:", copied)
    copy("cpg/themes/water_drop/images/orange_carret.gif", ensure("gallery"))

    # ---------- 占位图
    d = ensure("placeholders")
    placeholder(os.path.join(d, "logo.png"), 380, 56, "THUMB LOGO (MISSING)")
    placeholder(os.path.join(d, "banner.png"), 300, 60, "ADVERTISEMENT")
    placeholder(os.path.join(d, "smflogo.png"), 380, 56, "THUMB FORUM LOGO (MISSING)")
    placeholder(os.path.join(d, "thumb.png"), 100, 75, "NO IMAGE")
    placeholder(os.path.join(d, "photo.png"), 800, 600, "ORIGINAL PHOTO NOT ARCHIVED")
    placeholder(os.path.join(d, "avatar.png"), 60, 60, "")
    placeholder(os.path.join(d, "opml.png"), 40, 14, "OPML")
    placeholder(os.path.join(d, "flag.png"), 16, 11, "")

    print("assets ready:", PUB)
    return 0


if __name__ == "__main__":
    sys.exit(main())
