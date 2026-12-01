# 阶段 1 — 环境核查报告

- 日期：2026-12-02（Asia/Shanghai）
- 结论：**通过**。外网（经代理）、浏览器渲染/取 DOM、Node/pnpm/Python/git 工具链均可用；Wayback 目标快照可达。

## 1. 外网访问

| 目标 | 直连 | 备注 |
| --- | --- | --- |
| `example.com` | 200（约 10s，偏慢） | 可用 |
| `www.baidu.com` | 200（0.4s） | 可用 |
| `github.com` | 200（1.7s） | 可用 |
| `registry.npmjs.org` | 200（0.2s） | 可用 |
| `registry.npmmirror.com` | 200（0.3s） | 可用 |
| `pypi.org` | 200（1.3s） | 可用 |
| `archive.org` / `web.archive.org` | **000 超时** | DNS 污染：`web.archive.org` → `166.111.8.28`、`31.13.82.169` |

**解决**：本机 `127.0.0.1:7897` 有可用 HTTP 代理（出口 IP `185.244.208.137`）。

```
curl -x http://127.0.0.1:7897 https://web.archive.org/            → 200
curl -x http://127.0.0.1:7897 https://web.archive.org/web/2006/http://www.thumb.org.cn/
                                                                  → 302 Location: .../web/20061115005835/http://www.thumb.org.cn/
```

**重要**：内置 `web_fetch` 工具直连外网、不走代理，抓 `archive.org` 会报 `fetch failed`；
阶段 2 抓取一律用 `curl -x http://127.0.0.1:7897`（或脚本内 `requests(proxies=...)`）。

## 2. 浏览器

- 已安装：Microsoft Edge `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`（无 Chrome）。
- 无 Playwright / Puppeteer（Python 侧 `import playwright` 失败；Node 默认路径无该模块）。

已验证两条无需额外依赖的路子：

```bash
# 截图
msedge.exe --headless=new --disable-gpu --screenshot=out.png --window-size=1280,720 <URL>
# 取渲染后的 DOM（含 JS 执行结果）
msedge.exe --headless=new --dump-dom <URL>
```

证据：`edge_test.png`（渲染 example.com 成功，1280×720）。

后续若需交互式自动化（点击、登录态、滚动加载），两条备选：
1. `npm i puppeteer-core` + 启动 Edge `--remote-debugging-port=9222`（不下载浏览器，最轻）；
2. `npm i -D playwright` + `playwright install chromium`（下载约 150MB，功能最全）。

## 3. 开发工具链

| 工具 | 版本 / 路径 |
| --- | --- |
| Node.js | v24.21.0（DSH 运行时：`D:\DeepSeek Harness\home\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe`） |
| pnpm | 11.28.5 |
| npm | 11.9.0 |
| Python | 3.12.14（numpy 2.3.5 / pandas 3.0.1 / Pillow 12.3.0 / lxml 6.1.3 / python-docx / python-pptx / openpyxl / XlsxWriter） |
| git | 2.56.0.windows.4.niugit |

注意：Node/pnpm/Python 是 DSH 自带的运行时，**不在系统 PATH 中**。脚本里用绝对路径，
或在命令前 `export PATH=".../node/bin:$PATH"`。

git 仓库已在项目根初始化并做了首次提交，`.gitignore` 排除了 `.tmp/`、`node_modules/` 等。

## 3.5 预检：目标快照确实存在且是正经站点

阶段 1 顺带做了 3 次 HTTP 请求确认可行性（不算正式采集，原始件留在 `.tmp/`，未入库）：

```
GET  https://web.archive.org/web/2006/http://www.thumb.org.cn/
  → 302 → /web/20061115005835/http://www.thumb.org.cn/
  → 302 → /web/20061115005835id_/http://www.thumb.org.cn:8081/thumb/
  → 302 → /web/20061115005956id_/http://www.thumb.org.cn:8081/thumb/
  → 200 OK, text/html, 22,329 bytes, charset=gb2312
```

- 标题：**清华大学军乐队队友的家**（页面里 `<title>` 出现两次，原站原有的小毛病）
- 技术栈：Mambo CMS + `mambocn_blue` 模板；phpBB 论坛；Coppermine 相册；RSS/ATOM/OPML；
  注册/找回密码/站内搜索/联系页俱全 → 阶段 3 的"登录后界面"问题需在阶段 2 找注册或会员页快照。
- **结论**：存档可用、内容完整度看起来不错，阶段 2 值得投入。

### 端到端渲染验证（关键）

用 Edge + `--proxy-server` 直接打开了该快照，**图片等资源经 Wayback 重写后全部正常加载**：

```bash
msedge.exe --headless=new --disable-gpu --hide-scrollbars \
  --proxy-server="http://127.0.0.1:7897" --virtual-time-budget=20000 \
  --window-size=1024,768 --screenshot=wayback_home_20061115.png \
  "https://web.archive.org/web/20061115005956/http://www.thumb.org.cn:8081/thumb/"
```

截图见 `wayback_home_20061115.png`：

![2006-11-15 存档首页](wayback_home_20061115.png)

截图中可见内容（阶段 2 的采集线索）：

- 左侧栏：首页 / 军乐队介绍 / THUMB 新闻 / 乐队指挥 / THUMB 论坛 / 精彩相册 /
  周乃森音乐教育基金 / 新队友登记注册 / 搜索
- 登录框（用户名、密码、「记住我」、「登录」、「忘记密码」）→ 阶段 3 需要"登录后界面"的处理
- 站点计数器（0:31 / 20:41 / 10:30 / 0:13 四个数字块）、RSS 0.91/1.0/2.0/ATOM/OPML 按钮、
  「在线人数：现在有 3 位访客 在线」
- 首页正文：10 月 15 日活动相片、军队友联络会联系信息、更名会员费缴纳帐号信息
- Wayback 顶部工具栏显示该时段共 **4 captures，2006-10-23 ~ 2006-11-24**

## 4. 遗留风险

1. 代理是用户侧软件（Clash 类），端口 `7897` 可能变化；阶段 2 脚本应把端口做成参数/环境变量。
2. Wayback 抓取可能慢或限流（429/503），需要重试与 `id_` 原始字节模式。
3. 老站可能是 GB2312 编码 + 表格布局 + 可能的 Flash，复刻时需确认字符集与资源缺失情况。

## 5. 下一步

进入阶段 2：用 CDX API 枚举快照 → 抓首页与内页原始字节 → 并行搜集文字线索。

---

# 附：收尾补记（同日，按用户最终指示）

用户确认：没有人工线索、也找不到原始文件；基准年份取"最晚的、确实是军乐队的快照"；
论坛/相册有啥还原啥、缺的占位；登录后界面找不到就留空；并要按时间与 URL 特征剔除域名被侵占期的抓取。

## A. 真站存活窗口（决定性结论）

`timemap` 给出 `http://www.thumb.org.cn:8081/thumb/` 的**全部** 4 个快照：

| # | 时间戳 | UTC 时间 | 备注 |
| - | --- | --- | --- |
| 1 | `20061023164343` | 2006-10-23 16:43:43 | 最早，对应用户记忆的"10-22 前后"（:80 根域名 302 过来） |
| 2 | `20061106220823` | 2006-11-06 22:08:23 | |
| 3 | `20061115005956` | 2006-11-15 00:59:56 | 阶段 1 截图所用 |
| 4 | `20061124145629` | **2006-11-24 14:56:29** | **最新且确属真站 → 基准版本** |

**基准版本定为 `20061124145629`**；其余三个作为对照（可看 1 个月内站点内容的变化）。

> CDX 的坑：端口会被归一化成 `:80`，所以用 `url=thumb.org.cn:8081/thumb/*` 查是空数组。
> 要枚举这种站点，用 `https://web.archive.org/web/timemap/link/<完整URL含端口>` 才准确。

## B. 域名侵占证据（筛选规则的实际依据）

| 抓取时间 | URL | 内容 | 判定 |
| --- | --- | --- | --- |
| 2006-10-23 ~ 11-24 | `www.thumb.org.cn:8081/thumb/` | 「清华大学军乐队队友的家」，Mambo + GB2312 | ✅ 真站 |
| 2007-10-09 起 | `www.thumb.org.cn/` | 「北京上海深圳广州预定宾馆..酒店定房…」，数千个 `/jiudian/...` 页面 | ❌ 酒店站 |
| 2008-01-27 | `thumb.org.cn/` | 关键词堆积的导航/停放页（title 仅 `thumb.org.cn`） | ❌ 停放页 |
| 2019-07-17 | `thumb.org.cn/` | 404 | ❌ 空 |
| 2021-09-28 | `thumb.org.cn/` | 成人视频站 | ❌ 完全无关 |

**筛选规则（阶段 2 执行）**：只采 `2006-10-23 ~ 2006-11-24` 时间窗、且 URL 落在 `:8081/thumb/` 下的资源；
其余一律不入库。这样能天然绕开 2007 年起上万个无关页面（CDX 里 `jiudian` 系列就有上千条，全量抓会浪费大量时间）。

## C. 环境自检已脚本化

`tools/env_check.sh` 把本报告的检查项固化成可重复命令（代理端口、Wayback、CDX、工具链、Edge、磁盘、git），
本次运行输出存档为 `env_check_2026-12-02.txt`，结果 **0 FAIL**。换机器或换代理端口后重跑即可。

## D. 最终结论

阶段 1 全部检查项通过；可行性已由真实抓取 + 真实渲染双重验证；
基准版本、筛选规则、各缺失项的处理方式均已确认并写入 `AGENTS.md`。可以进入阶段 2。
