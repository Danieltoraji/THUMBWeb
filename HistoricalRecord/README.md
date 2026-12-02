# HistoricalRecord — 历史资料仓库

本目录保存清华军乐队老官网（`http://www.thumb.org.cn`）的一切历史资料，供复刻使用。

## 原则

1. **只增不改**：抓取下来的原始字节（HTML/CSS/JS/图片）原样保存，不手工编辑。
2. **可追溯**：每个文件都要能回答"从哪来、什么时候抓的、原始 URL 是什么"。
3. **大文件慎入 Git**：整站镜像、视频等放本地但不提交（见根目录 `.gitignore`）。

## 目录

| 目录 | 内容 |
| --- | --- |
| `phase1_env/` | 阶段 1 环境核查证据：报告、浏览器截图、版本清单 |
| `snapshots/` | 阶段 2：Wayback 快照原始字节，按抓取批次/时间戳分目录，附 `manifest.json` |
| `snapshots/preview/` | 论坛、相册等页面的 Wayback 实拍预览图（证明存档可用） |
| `search/` | 阶段 2：搜索引擎、BBS、新闻、校友回忆等文字线索与摘录 |
| `notes/` | 阶段 2：技术栈分析、栏目结构、页面清单、复原决策记录 |

## 已有产物

- `notes/archive-survey-2026-12-02.md` —— 外部存档排查结论 + Wayback 实况（论坛/相册都比想象中完整）
- `notes/wayback-inventory-2006.md` —— 真站 200 captures / 121 unique URL 的完整清单
- `notes/mirror-run-2026-12-02.md` —— 阶段 2 镜像报告（抓了什么、缺什么、踩了什么坑）
- `notes/site-map-2006.md` —— 85 个 HTML 页面的标题/编码/大小/快照时间
- `notes/missing-resources.md` —— 955 项缺失引用（大部分是动作链接与未爬图片）
- `notes/content-inventory.md` —— **内容底稿**：导航、7 篇文章、论坛 61 主题、相册 5 个可还原相册、路由建议
- `notes/template-structure.md` —— **模板结构**：三套模板的布局尺寸、配色、字体、资源缺口
- `notes/content-data.json` —— 结构化抽取（文章 23、版面 6、主题 61、相册图 44）
- `notes/pages-text/` —— 80 个页面的纯文本（含索引 `index.md`）
- `snapshots/mirror/` —— **1.6 MB 原始字节**，按原站路径组织，可直接用于复刻
- `snapshots/manifest.jsonl` / `mirror-summary.json` —— 抓取记录与汇总
- `snapshots/preview/forum-20061115.png`、`cpg-20061124.png` —— 论坛与相册的存档渲染截图

## 命名约定

- 快照目录：`snapshots/<wayback_ts>/…`，其中 `<wayback_ts>` 为 14 位时间戳（如 `20061115005835`）。
- 单页导出：`<截断路径或 index>.<ext>`；路径中的 `/` 换成 `__`。
- 每个批次写一份 `manifest.json`：`{source_url, wayback_ts, fetched_at, http_status, sha256, file}`。

## 阶段 1 结论速览

- 直连 Wayback 被 DNS 污染阻断，需走本地代理 `127.0.0.1:7897`。
- 目标快照确认存在：`20061115005835`（2006-11-15）。
- 环境报告：`phase1_env/report.md`。
