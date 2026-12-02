# snapshots — Wayback 镜像区

本目录保存从 Wayback Machine 抓下来的老站**原始字节**与抓取记录。原则：只增不改。

## 目录结构

```
snapshots/
├── cdx/wayback-cdx-2006.json      CDX 原始结果（200 条抓取记录，2006 真站窗口）
├── mirror/                        按原站路径组织的原始字节（index.html、cpg/…、forum/…）
│   ├── index.html
│   ├── cpg/…
│   ├── forum/…
│   └── …
├── manifest.jsonl                 每个抓取对象一行 JSON（URL、时间戳、状态、sha256…）
├── mirror-summary.json            最近一次抓取运行的汇总
├── mirror-analysis.json           分析结果（页面清单、缺失项、编码分布）
└── preview/                       论坛/相册等页面的 Wayback 渲染截图
```

## manifest.jsonl 字段

| 字段 | 含义 |
| --- | --- |
| `ok` | 是否成功保存 |
| `url` | 原始 URL（`&amp;` 已还原成 `&` 便于阅读） |
| `ts` | 实际采用的 Wayback 时间戳 |
| `final_url` | 跟随 302 后的最终回放 URL |
| `status` / `bytes` / `sha256` | HTTP 状态、字节数、内容哈希 |
| `mime` / `area` / `path` | 类型、所属区域、镜像内相对路径 |
| `fetched_at` | 抓取时刻（Asia/Shanghai） |

## 复现 / 续抓

```bash
# 需要本地代理（直连 archive.org 被 DNS 污染）
python tools/mirror_wayback.py                 # 跳过已成功项，只补失败
python tools/mirror_wayback.py --refresh-cdx   # 重新拉 CDX
python tools/analyze_mirror.py                 # 重新生成页面/缺失清单
```

## 已知坑

1. **`&amp;` 实体**：Wayback 对老站 query 参数是以 HTML 实体形式存的，`id_` 回放必须用
   `...?album=lastup&amp;cat=0`（字面量 `&amp;`），还原成 `&` 会 404。脚本已自动处理。
2. **端口 8081**：CDX 查询带端口 URL 时不能加 `matchType`，要直接 wildcard。
3. **路径冲突**：`cpg/` 与 `cpg/?`、`cpg/index.php` 与 `cpg/index.php?` 会映射到同一文件，
   后抓的覆盖先抓的（内容几乎相同）。
