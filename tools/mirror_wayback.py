# -*- coding: utf-8 -*-
"""从 Wayback Machine 镜像「清华大学军乐队队友的家」真站窗口（2006-10-23 ~ 2006-12-03）。

用法:
    python tools/mirror_wayback.py                     # 全量镜像
    python tools/mirror_wayback.py --limit 5           # 先抓 5 个试跑
    python tools/mirror_wayback.py --only-area cpg     # 只抓某个区域
    python tools/mirror_wayback.py --proxy http://127.0.0.1:7890
    python tools/mirror_wayback.py --base-ts 20061124145629

产物:
    HistoricalRecord/snapshots/cdx/wayback-cdx-2006.json   CDX 原始结果
    HistoricalRecord/snapshots/mirror/<path>               原始字节（按站点路径组织）
    HistoricalRecord/snapshots/manifest.jsonl              每文件一条抓取记录
    HistoricalRecord/snapshots/mirror-summary.json         本次汇总

设计:
    * 只增不改：已成功的 URL 默认跳过（可重跑补齐失败项）。
    * 失败不中断：429/5xx 退避重试，最终记为 error 继续下一个。
    * 记录 sha256 + 原始 URL + 实际快照时间戳，可追溯。
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:  # 让日志在 Windows 控制台/重定向里都用 UTF-8
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
DEFAULT_OUT = os.path.join(ROOT, "HistoricalRecord", "snapshots")
DEFAULT_PROXY = "http://127.0.0.1:7897"
BASE_TS = "20061124145629"
PREFIX = "http://www.thumb.org.cn:8081/thumb/"
CDX_URL = ("https://web.archive.org/cdx/search/cdx"
           "?url=http://www.thumb.org.cn:8081/thumb/*"
           "&output=json&fl=timestamp,original,statuscode,mimetype,length&limit=5000")
UA = "THUMBWeb-Archive-Mirror/0.1 (historical site replication; personal research)"
RETRY_CODES = {408, 425, 429, 500, 502, 503, 504, 520, 521, 522, 523, 524, 525}


# ---------------------------------------------------------------- 工具函数

def opener_for(proxy: str):
    handlers = [urllib.request.ProxyHandler({"http": proxy, "https": proxy})]
    return urllib.request.build_opener(*handlers)


def http_get(opener, url: str, timeout: int = 120):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return opener.open(req, timeout=timeout)


def fetch_with_retry(opener, url: str, attempts: int = 5, quiet: bool = False):
    """返回 (status_code, bytes, final_url)；彻底失败抛异常。"""
    delay = 5
    last = None
    for i in range(attempts):
        try:
            resp = http_get(opener, url)
            data = resp.read()
            return resp.status, data, resp.geturl()
        except urllib.error.HTTPError as e:
            last = e
            if e.code in RETRY_CODES:
                if not quiet:
                    print("    [retry] HTTP %s, sleep %ss" % (e.code, delay), flush=True)
                time.sleep(delay)
                delay = min(delay * 2, 120)
                continue
            # 404 等直接返回，由调用方记录
            return e.code, b"", url
        except Exception as e:  # URLError / timeout / 连接重置
            last = e
            if not quiet:
                print("    [retry] %s, sleep %ss" % (type(e).__name__, delay), flush=True)
            time.sleep(delay)
            delay = min(delay * 2, 120)
    raise RuntimeError("fetch failed after %d attempts: %s (%s)" % (attempts, url, last))


def load_cdx(opener, cache_path: str, refresh: bool = False):
    if os.path.exists(cache_path) and not refresh:
        with open(cache_path, "r", encoding="utf-8") as f:
            rows = json.load(f)
        print("CDX 缓存命中: %s (%d rows)" % (cache_path, max(0, len(rows) - 1)), flush=True)
        return rows
    print("拉取 CDX ...", flush=True)
    status, data, _ = fetch_with_retry(opener, CDX_URL, attempts=4)
    if status != 200:
        raise RuntimeError("CDX 拉取失败 HTTP %s" % status)
    rows = json.loads(data.decode("utf-8"))
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("CDX rows: %d" % max(0, len(rows) - 1), flush=True)
    return rows


def area_of(original: str) -> str:
    for k in ("/cpg/", "/forum/", "/administrator/", "/templates/",
              "/images/", "/components/", "/mambots/", "/modules/", "/language/"):
        if k in original:
            return k.strip("/")
    return "site-root"


def relpath_of(original: str) -> str:
    """把原始 URL 映射成镜像里的相对文件路径（保留可读性）。"""
    parts = urllib.parse.urlsplit(original)
    path = urllib.parse.unquote(parts.path)
    if path.startswith("/thumb/"):
        rel = path[len("/thumb/"):]
    elif path in ("/thumb", ""):
        rel = ""
    else:
        rel = path.lstrip("/")
    rel = rel.replace("\\", "_")
    if parts.query:
        q = urllib.parse.quote(urllib.parse.unquote(parts.query), safe="")
        base = rel or "index"
        if "/" in base:
            head, name = base.rsplit("/", 1)
            rel = head + "/" + name + "__q__" + q
        else:
            rel = base + "__q__" + q
    if rel == "" or rel.endswith("/"):
        rel += "index.html"
    elif not os.path.splitext(rel)[1]:
        rel += ".html"
    # Windows 非法字符兜底
    rel = re.sub(r'[<>:"|?*]', "_", rel)
    return rel


def short_hash(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]


def choose_ts(url: str, captures: list, base_ts: str) -> str:
    """每个 URL 取最晚一次抓取；首页固定用 base_ts（若存在）。"""
    ts = [c["timestamp"] for c in captures]
    if url == PREFIX and base_ts in ts:
        return base_ts
    return max(ts)


# ---------------------------------------------------------------- 主流程

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", default=DEFAULT_PROXY)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--base-ts", default=BASE_TS)
    ap.add_argument("--sleep", type=float, default=0.8, help="每次请求后的间隔秒数")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only-area", default="")
    ap.add_argument("--refresh-cdx", action="store_true")
    args = ap.parse_args()

    out = os.path.abspath(args.out)
    mirror = os.path.join(out, "mirror")
    manifest_path = os.path.join(out, "manifest.jsonl")
    cdx_path = os.path.join(out, "cdx", "wayback-cdx-2006.json")
    os.makedirs(mirror, exist_ok=True)

    opener = opener_for(args.proxy)
    rows = load_cdx(opener, cdx_path, args.refresh_cdx)

    header = rows[0]
    data = rows[1:]

    # 按 URL 归组
    by_url = {}
    for row in data:
        rec = dict(zip(header, row)) if isinstance(row, list) else row
        raw = rec["original"]
        url = raw.replace("&amp;", "&")
        # 老站抓取时把 & 存成了 &amp;，Wayback 的 id_ 回放必须用原样实体形式
        rec["_fetch_url"] = raw if "&amp;" in raw else url
        by_url.setdefault(url, []).append(rec)

    # 已成功项（支持重跑）
    done = set()
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    m = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if m.get("ok"):
                    done.add(m["url"])

    targets = []
    for url, recs in sorted(by_url.items()):
        if args.only_area and area_of(url) != args.only_area:
            continue
        # 只抓 200 的抓取记录（302/301 是跳转页，404 无内容）
        ok_recs = [r for r in recs if r["statuscode"] == "200"] or recs
        ts = choose_ts(url, ok_recs, args.base_ts)
        mime = ok_recs[0]["mimetype"] if ok_recs else ""
        fetch_url = next((r["_fetch_url"] for r in ok_recs if r["timestamp"] == ts),
                         ok_recs[0]["_fetch_url"])
        targets.append((url, ts, mime, fetch_url))

    if args.limit:
        targets = targets[: args.limit]

    print("待抓取 %d 个 URL（已完成 %d）" % (len(targets), len(done)), flush=True)

    stats = {"total": len(targets), "ok": 0, "failed": 0, "skipped": 0,
             "bytes": 0, "by_mime": {}, "errors": []}
    started = time.time()

    with open(manifest_path, "a", encoding="utf-8") as mf:
        for i, (url, ts, mime, fetch_url) in enumerate(targets, 1):
            if url in done:
                stats["skipped"] += 1
                continue
            wb_url = "https://web.archive.org/web/%sid_/%s" % (ts, fetch_url)
            rel = relpath_of(url)
            dest = os.path.join(mirror, rel)
            tag = "[%d/%d]" % (i, len(targets))
            try:
                status, body, final_url = fetch_with_retry(opener, wb_url)
                if status == 200 and body:
                    os.makedirs(os.path.dirname(dest) or mirror, exist_ok=True)
                    try:
                        with open(dest, "wb") as f:
                            f.write(body)
                        saved = dest
                    except OSError:
                        # 超长/非法路径兜底：改用哈希名
                        saved = os.path.join(mirror, "_longnames",
                                             short_hash(url) + ".bin")
                        os.makedirs(os.path.dirname(saved), exist_ok=True)
                        with open(saved, "wb") as f:
                            f.write(body)
                        rel = os.path.relpath(saved, mirror)
                    digest = hashlib.sha256(body).hexdigest()
                    rec = {"ok": True, "url": url, "ts": ts, "final_url": final_url,
                           "status": status, "bytes": len(body), "sha256": digest,
                           "mime": mime, "area": area_of(url), "path": rel,
                           "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
                    stats["ok"] += 1
                    stats["bytes"] += len(body)
                    stats["by_mime"][mime or "?"] = stats["by_mime"].get(mime or "?", 0) + 1
                    print("%s 200 %6dB  %s -> %s" % (tag, len(body), url, rel), flush=True)
                else:
                    rec = {"ok": False, "url": url, "ts": ts, "status": status,
                           "bytes": len(body), "area": area_of(url),
                           "error": "empty body" if status == 200 else "http %s" % status}
                    stats["failed"] += 1
                    stats["errors"].append({"url": url, "status": status})
                    print("%s FAIL %s  %s" % (tag, status, url), flush=True)
                mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
                mf.flush()
            except Exception as e:
                stats["failed"] += 1
                stats["errors"].append({"url": url, "error": str(e)})
                print("%s ERROR %s  (%s)" % (tag, url, e), flush=True)
                mf.write(json.dumps({"ok": False, "url": url, "ts": ts,
                                     "error": str(e), "area": area_of(url)},
                                    ensure_ascii=False) + "\n")
                mf.flush()
            time.sleep(args.sleep)

    elapsed = time.time() - started
    summary = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
               "base_ts": args.base_ts, "proxy": args.proxy,
               "elapsed_sec": round(elapsed, 1), **stats}
    with open(os.path.join(out, "mirror-summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n== 汇总 ==", flush=True)
    print("ok=%d failed=%d skipped=%d bytes=%d elapsed=%.0fs"
          % (stats["ok"], stats["failed"], stats["skipped"], stats["bytes"], elapsed), flush=True)
    for k, v in sorted(stats["by_mime"].items()):
        print("  %-24s %d" % (k, v), flush=True)
    if stats["errors"]:
        print("失败清单（前 20）:", flush=True)
        for e in stats["errors"][:20]:
            print("  ", e, flush=True)
    return 0 if stats["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
