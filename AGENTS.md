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
  → 阶段 2 枚举时**必须带端口 8081 与 `/thumb/` 前缀**，否则会漏掉内页。
- 快照首页标题：**「清华大学军乐队队友的家」**（`<title>` 重复出现两次，属原站瑕疵，复刻时注意）。
- 技术栈（已据存档实证）：**Mambo CMS**（`mambocn_blue` 模板，meta generator "Mambo 2000-2005"）
  + **SMF 1.0.3 论坛**（`/thumb/forum/`，Simple Machines Forum，非 phpBB）
  + **Coppermine 相册**（`/thumb/cpg/`）；另有 RSS/ATOM/OPML 聚合、站内搜索（`com_search`）、
  `com_contact` 联系页、Mambo 后台入口 `administrator/`、`./conductors/conductor.html` 静态页。
- **Wayback 实况（2026-12-02 实测）**：真站共 **200 captures / 121 unique URL**，
  时间 2006-10-23 ~ **2006-12-03**；其中相册 99、论坛 50、站点根 31、后台 9、图片/模板 11。
  论坛有 6 个版面（71 主题/240 帖/103 会员），相册有 171 图/16 相册/2 类别。
  外部存档（archive.today、Memento、Common Crawl、中国Web信息博物馆、各搜索引擎）均已排查，无异源副本。
  详见 `HistoricalRecord/notes/archive-survey-2026-12-02.md` 与 `wayback-inventory-2006.md`。

## 2. 三大阶段（用户指定）

1. **阶段 1 — 环境核查**：确认外网访问、浏览器操作等基本功能可用，确认各种基础开发工具可用。
   本阶段可以适当快些。→ 已于 2026-12-02 完成，报告见 `HistoricalRecord/phase1_env/report.md`。
2. **阶段 2 — 资料搜集**：在各种网站、搜索引擎上寻找该网站的快照、功能描述等历史资料，
   存放整理到 `HistoricalRecord/`。可能包括源代码、截图、文字叙述等。本阶段要细致。
   → 已于 2026-12-02 完成：镜像 1.6 MB + 页面/缺失/内容/模板四份清单。
3. **阶段 3 — 复刻**：资料充足后进行复刻。鉴于项目规模，**先做纯前端**。
   涉及登录等后端操作的：若存有登录后界面则直接进入，否则留空；缺失资源用占位符。
   → 已于 2026-12-02 完成：纯前端站点在 `site/`（Vite + 原生 JS），23 条路由全部通过 headless 冒烟测试。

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
- **`&amp;` 坑（务必记住）**：老站 URL 的 query 分隔符在 Wayback 里存成字面量 `&amp;`，
  `id_` 回放必须原样用 `...?album=lastup&amp;cat=0`；还原成 `&` 会 404。
  `tools/mirror_wayback.py` 已自动处理。
- 探测某站全部快照：`https://web.archive.org/cdx/search/cdx?url=thumb.org.cn&matchType=domain&output=json`（同样走代理）。
- 抓取/分析工具：`tools/mirror_wayback.py`（带重试/断点续抓/写 manifest）、`tools/analyze_mirror.py`（生成页面与缺失清单）。

## 4. 关键决策（用户已确认，2026-12-02）

1. **不做人脉路线**：用户没有队员/校友线索，也拿不到原始文件。只依赖公开存档。
2. **基准版本 = 最晚的、确实属于军乐队的快照** → 首页取 `20061124145629`（2006-11-24 14:56:29 UTC）。
   更早的 `20061023164343` / `20061106220823` / `20061115005956` 作对照；
   全站最晚一次真站抓取是 `20061203034549`（相册图片），用于补细节，不作为首页基准。
3. **论坛、相册**：有存档就还原；缺失的用占位符。
4. **登录后界面**：找不到快照就留空（入口可留，页面不做假数据）。
5. **必须按时间 + URL 过滤域名侵占期的抓取**（详见下表），否则会掉进上万个无关页面。

### 真站存活窗口（已实证）

首页 `http://www.thumb.org.cn:8081/thumb/` 有 4 个 memento：2006-10-23、11-06、11-15、**11-24**。
但**全站**（含论坛/相册/后台）共 **200 captures / 121 unique URL**，时间跨到 **2006-12-03**。
之后域名即被侵占，任何 2007 年及以后的抓取一律**不是**军乐队内容。

| 期间 | 内容 | 判定 |
| --- | --- | --- |
| 2006-10-23 ~ 2006-12-03 | 「清华大学军乐队队友的家」+ SMF 论坛 + Coppermine 相册，GB2312 | ✅ 唯一真站窗口 |
| 2007-10 起 | 酒店预订站（`/jiudian/...`，上千页） | ❌ 排除 |
| 2008-01 | 关键词导航/停放页 | ❌ 排除 |
| 2021-09 | 成人视频站 | ❌ 排除 |

**枚举带端口站点的正确姿势**（CDX 的坑，已实测）：

```bash
# ✅ 可以：不带 matchType，直接 wildcard
https://web.archive.org/cdx/search/cdx?url=http://www.thumb.org.cn:8081/thumb/*&output=json
# ✅ 单页也可以：url=http://www.thumb.org.cn:8081/thumb/（不带 matchType）
# ❌ 不行：matchType=prefix 对带端口的 URL 返回 []
# ❌ 不行：from/to 时间窗查询只回 :80 的 7 条，查不到 :8081 的真站
```

## 5. 目录约定

```
AGENTS.md                  项目记忆（本文件）
HistoricalRecord/          历史资料仓库（只增不改原件）
  README.md                资料索引与命名约定
  phase1_env/              阶段 1 环境核查证据（报告、截图、版本清单）
  snapshots/               阶段 2：Wayback 快照原始字节 + manifest + preview
  notes/                   阶段 2：分析、内容底稿、模板结构、pages-text、复刻截图
site/                      阶段 3：纯前端复刻站（Vite 7 + 原生 JS，hash 路由）
  src/data/                从存档自动抽取的 JSON（articles/forum/gallery/site）
  src/pages/               main.js / forum.js / gallery.js 三套页面模块
  src/styles/              base + mambo / forum / gallery 三套模板样式
  public/assets/           存档可用图片 + placeholders 占位图
  README.md                运行方式、路由表、复刻约定
  dist/                    构建产物（gitignore）
tools/                     抓取、分析、导出、占位图脚本
```

- 存档资料一律保留原始字节，不改写、不"美化"；分析产物写到 `notes/`。
- 文件名优先 ASCII，中文说明写在 README/notes 中，避免 Windows 编码坑。
- 提交前确认没有把大体积二进制（视频、整站镜像）误提交；看 `.gitignore`。

## 6. 待办 / 下一步（三个阶段均已交付，以下为可选增强）

- [x] 阶段 1：环境核查（代理 + Wayback + Edge + 工具链）。
- [x] 阶段 2：镜像 200 captures / 121 URL，产出页面/缺失/内容/模板四份清单。
- [x] 阶段 3：纯前端复刻站 `site/`，23 条路由 headless 冒烟全过，`vite build` 通过。
- [x] 部署到 GitHub Pages：<https://danieltoraji.github.io/THUMBWeb/>（workflow 自动发布）。
- [ ] 可选：用其它 3 个首页快照（10-23 / 11-06 / 11-15）做"时间轴对比"模式。
- [ ] 可选：为相册/论坛补充更多占位图或手绘还原模板图标。
- [ ] 可选：若将来拿到登录后页面存档，替换登录演示模式。

## 7. 阶段 3 复刻站要点（`site/`）

- 命令（在 `site/` 下）：
  `pnpm install` → `pnpm dev`(5173) → `pnpm build` → `pnpm preview`(4173)。
  本机可用 DSH 自带 Node + pnpm：`node <...>/pnpm/bin/pnpm.mjs install --dir site`。
  注意 `site/pnpm-workspace.yaml` 里是 `onlyBuiltDependencies: [esbuild]` + `strictDepBuilds: false`
  （pnpm 11 在 CI 下需要后者，否则忽略 esbuild 构建脚本会直接报错）。
- 数据管线：`tools/export_site_data.py` 从 `HistoricalRecord/snapshots/mirror/` 抽取
  → `site/src/data/*.json`。**存档数据变了要重跑此脚本**。
- 资源管线：`tools/build_assets.py` 复制存档图片到 `site/public/assets/` 并生成占位图
  （logo/banner/thumb/photo/avatar/opml），缺失资源的处理全站统一。
- 复刻约定：文字不改写；缺失页面/图片用占位；登录/注册/搜索只做外观（提交弹“演示模式”）；
  hash 路由（`#/forum/board/2` 等），静态托管无需后端。
- 视觉：主站 Mambo 780px 红/蓝、论坛 SMF 浅蓝表格、相册 Coppermine 灰蓝自适应；
  配色与字号取自存档 `template_css.css` / `style.css`，详见 `notes/template-structure.md`。
- 验证据：`notes/replica-screenshots/`（home/forum/gallery/album/topic/board/about/intro 实拍）。

### 部署（2026-12-02 已上线）

- GitHub 仓库：<https://github.com/Danieltoraji/THUMBWeb>（public，默认分支 `main`）
- 自动部署：`.github/workflows/deploy.yml`，push `main` → pnpm install/build → 发布 `site/dist` 到 Pages
- 线上地址：<https://danieltoraji.github.io/THUMBWeb/>（Vite `base: './'`，子路径正常）
- Pages 已在仓库 settings 里启用（build_type=workflow）；首次推送时因 OAuth token 缺少
  `workflow` scope 被拒，需 `gh auth refresh -s workflow`。
- **CI 坑**：pnpm 11 在 CI 下会把“未批准的 build script”（esbuild）当错误（`ERR_PNPM_IGNORED_BUILDS`），
  已在 `site/pnpm-workspace.yaml` 里设 `strictDepBuilds: false` 解决，并固定 pnpm 11.28.5；
  本地用 `CI=true pnpm install --frozen-lockfile` 可复现验证。
