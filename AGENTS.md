# THUMBWeb — 清华大学军乐队老官网复刻

本文件是本仓库的项目级长期记忆，每次会话自动加载。做重要决策、确立新约定后随手更新。

## 1. 项目背景与目标

- 清华大学军乐队（THUMB, Tsinghua University Military Band）曾有自己的官网，URL 为 `http://www.thumb.org.cn`。
- 该站现已不可访问：原域名后来被他人侵占/抢注。
- 目标：通过考察历史资料与存档备份（Wayback Machine、搜索引擎缓存、校友回忆、图片存档等），
  用现代前端技术**原原本本地复刻**老官网。
- 已知线索（用户初步调研）：2006-10-22 前后 Wayback Machine 保留了快照。
  **阶段 1 已实证**：`https://web.archive.org/web/2006/http://www.thumb.org.cn/`
  会 302 到 `20061115005835`（2006-11-15 00:58:35 UTC）的快照。
- **站点真实入口并非裸域名**：`http://www.thumb.org.cn/` 302 →
  `http://www.thumb.org.cn:8081/thumb/`（8081 端口 + `/thumb/` 子目录），
  最终落到快照 `20061115005956`，页面 200 OK、22 KB、GB2312。
  → 阶段 2 枚举 CDX 时**必须带端口 8081 与 `/thumb/` 前缀**，否则会漏掉内页。
- 快照首页标题：**「清华大学军乐队队友的家」**（`<title>` 重复出现两次，属原站瑕疵，复刻时注意）。
- 技术栈预判（据首页源码）：**Mambo CMS**（`mambocn_blue` 模板，meta generator "Mambo 2000-2005"），
  论坛为 phpBB（`/thumb/forum/`，有 `action=register`、`lostPassword`），
  相册为 Coppermine（`/thumb/cpg/`），另有 RSS/ATOM/OPML 聚合、站内搜索（`com_search`）、
  `com_contact` 联系页、`./conductors/conductor.html` 静态页。

## 2. 三大阶段（用户指定）

1. **阶段 1 — 环境核查**：确认外网访问、浏览器操作等基本功能可用，确认各种基础开发工具可用。
   本阶段可以适当快些。→ 已于 2026-12-02 完成，报告见 `HistoricalRecord/phase1_env/report.md`。
2. **阶段 2 — 资料搜集**：在各种网站、搜索引擎上寻找该网站的快照、功能描述等历史资料，
   存放整理到 `HistoricalRecord/`。可能包括源代码、截图、文字叙述等。本阶段要细致。
3. **阶段 3 — 复刻**：资料充足后进行复刻。鉴于项目规模，**先做纯前端**。
   涉及登录等后端操作的：若存有登录后界面则直接进入，否则留空；缺失资源用占位符。

## 3. 环境事实（阶段 1 实测，2026-12-02）

| 项 | 结论 |
| --- | --- |
| 本机直连 `web.archive.org` | ✗ 失败。DNS 被污染（解析到 166.111.8.28 / 31.13.82.169），curl 超时 |
| 本地代理 | ✓ `127.0.0.1:7897` 可用（HTTP 代理，出口 IP 185.244.208.137） |
| Wayback（走代理） | ✓ root 200；目标快照 302 → 20061115005835 |
| `web_fetch` 工具 | 直连外网，**不走代理**；抓 archive.org 会 `fetch failed`，需改用 curl + 代理 |
| 普通外网 | ✓ example.com / baidu / github / npm / pypi 均可达 |
| Node | v24.21.0（DSH 运行时自带，非系统全局） |
| pnpm | 11.28.5（`node pnpm.mjs`） |
| npm | 11.9.0；registry.npmjs.org 直连 200 |
| Python | 3.12.14（含 numpy/pandas/python-docx/pptx/openpyxl/Pillow/lxml） |
| git | 2.56.0 |
| 浏览器 | Microsoft Edge（`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`）；无 Chrome |
| 浏览器自动化 | Edge `--headless=new --screenshot` 与 `--dump-dom` 均已验证可用；**未安装 Playwright/Puppeteer** |
| 存档页端到端渲染 | ✓ Edge 加 `--proxy-server="http://127.0.0.1:7897"` 可直接打开 Wayback 快照，图片随 Wayback 重写正常加载 |

**抓取 Wayback 的标准姿势**（阶段 2 复用）：

```bash
curl -s -x http://127.0.0.1:7897 "https://web.archive.org/web/<ts>id_/<url>"
```

- `<ts>id_`：取原始字节（不做 Wayback 的链接改写/重写），用于忠实还原 HTML/CSS/图片。
- 探测某站全部快照：`https://web.archive.org/cdx/search/cdx?url=thumb.org.cn&matchType=domain&output=json`（同样走代理）。

## 4. 目录约定

```
AGENTS.md                  项目记忆（本文件）
HistoricalRecord/          历史资料仓库（只增不改原件）
  README.md                资料索引与命名约定
  phase1_env/              阶段 1 环境核查证据（报告、截图、版本清单）
  snapshots/               阶段 2：Wayback 快照原始字节（按时间戳分目录）
  search/                  阶段 2：搜索引擎/论坛/新闻等线索与摘录
  notes/                   阶段 2：分析与复原笔记
site/                      阶段 3：复刻后的纯前端站点（Vite + 原生/轻框架）
tools/                     抓取、镜像、比对等脚本
```

- 存档资料一律保留原始字节，不改写、不"美化"；分析产物写到 `notes/`。
- 文件名优先 ASCII，中文说明写在 README/notes 中，避免 Windows 编码坑。
- 提交前确认没有把大体积二进制（视频、整站镜像）误提交；看 `.gitignore`。

## 5. 待办 / 下一步

- [ ] 阶段 2：CDX API 列出 `thumb.org.cn` 全部快照与域名变体（www / 无 www / 其他路径）。
- [ ] 阶段 2：抓首页及各内页原始 HTML、CSS、JS、图片；记录 HTTP 状态与重定向。
- [ ] 阶段 2：搜索校史资料、校友回忆、BBS/新闻稿，补充站点功能描述（栏目、登录、留言板等）。
- [ ] 阶段 2：确认老站技术栈（表格布局？Flash？GB2312 编码？）与页面尺寸假设（800×600/1024×768）。
- [ ] 阶段 3：搭 Vite 前端骨架，按快照逐页复刻。
