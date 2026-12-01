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
| `search/` | 阶段 2：搜索引擎、BBS、新闻、校友回忆等文字线索与摘录 |
| `notes/` | 阶段 2：技术栈分析、栏目结构、页面清单、复原决策记录 |

## 命名约定

- 快照目录：`snapshots/<wayback_ts>/…`，其中 `<wayback_ts>` 为 14 位时间戳（如 `20061115005835`）。
- 单页导出：`<截断路径或 index>.<ext>`；路径中的 `/` 换成 `__`。
- 每个批次写一份 `manifest.json`：`{source_url, wayback_ts, fetched_at, http_status, sha256, file}`。

## 阶段 1 结论速览

- 直连 Wayback 被 DNS 污染阻断，需走本地代理 `127.0.0.1:7897`。
- 目标快照确认存在：`20061115005835`（2006-11-15）。
- 环境报告：`phase1_env/report.md`。
