# 阶段 2 首轮：Wayback 全量镜像报告

- 执行时间：2026-12-02 09:20–09:30（Asia/Shanghai）
- 工具：`tools/mirror_wayback.py`、`tools/analyze_mirror.py`
- 结论：**真站能抓的基本都抓下来了**——117 个对象、112 个文件、约 1.6 MB，
  覆盖首页 / Mambo 内容页 / SMF 论坛 / Coppermine 相册 / 后台登录页；仅 2 个 URL 未拿到（本身只是跳转记录）。

## 一、抓取结果

| 指标 | 数值 |
| --- | --- |
| CDX 抓取记录 | 200 条 |
| 去重后目标 URL | 119 |
| 成功保存 | **117** |
| 失败 | 2（`/thumb/forum`、`forum/index.php?action=help`，CDX 里只有 301/302 记录，无正文） |
| 落地文件 | 112（5 组 URL 映射到同一路径，后抓覆盖先抓） |
| 总字节 | 1,603,110 B ≈ 1.6 MB |
| 采用快照时间 | 2006-11-15 00:57:50 ~ 2006-12-03 03:45:49 |

按区域（成功项）：相册 **58**、论坛 **32**、站点根 **16**、图片 **6**、模板 **3**、后台 **2**。

按类型：HTML 85 页、JPEG 10、GIF 15、PNG 1、ICO 1、CSS 3、JS 2。

**编码**：47 个页面 GB2312/GB18030（Mambo 主站、SMF 论坛），38 个 UTF-8（Coppermine 相册）。
→ 阶段 3 复刻时两种编码都要能正确渲染。

## 二、抓到了什么（内容清单）

### 主站（Mambo）

- 首页 `index.html`（2006-11-24 基准版，22,328 B）
- 内容页：`com_content view id=13 / id=20 / id=24`、`blogsection id=0`、`blogcategory id=13`
  （即首页正文里提到的活动报道、联络会信息等）
- 联系页 `com_contact`、站内搜索 `com_search`、RSS 输出 `index2.php?option=com_rss`
- 静态页 `conductors/conductor.html`（标题《军子行健 志存高远－清华大学军乐队》）
- 模板 CSS `templates/mambocn_blue/css/template_css.css` + 少量主题图标

### 论坛（SMF 1.0.3）

- 论坛首页、`action=recent`（最新文章）、`action=stats`（统计中心，36 KB，含会员/主题统计）
- 5 个版面页：`board=1.0 / 2.0 / 4.0 / 5.0 / 6.0`（本站站务、军乐特快、90-99 响板、80-89 老树皮等）
- 4 个主题页：`topic=35.new / 68.new / 76.new / 77.new`
- 登录/注册页、4 个会员资料页（admin、renjia、thumblq、angelina7107）
- 主题 CSS `forum/Themes/classic/style.css` + 中文按钮图标 7 个

### 相册（Coppermine）

- 相册首页 + 3 个分类页（`cat=0/1/3`）
- **7 个相册列表页**：`album=9/10/11/12/13`、`album=lastup`、`album=lastcom`、`album=topn`、`album=toprated`、`album=9&page=3`
- 14 个图片详情页（`displayimage.php?...`），能读到图片标题，如
  「84年国庆之夜的短号声部」「88年全家福」「周乃森音乐教育基金第一届理事」「文革前老队友表演节目」
- 10 张相册缩略图原文件（JPEG，含中文文件名）+ 相册站点脚本/样式
- 登录页、上传/管理页的错误回显页

### 登录相关（按用户规则：入口照做，登录后留空）

- Mambo 后台：`administrator/`（页面标题 "Administration [Mambo]"）
- Coppermine：`cpg/login.php`、`cpg/admin.php`、`cpg/upload.php`、`cpg/catmgr.php`、`cpg/ratepic.php`
- SMF：`index.php?action=login`、`action=login2`、`action=register`

## 三、抓不到 / 缺失（详见 `missing-resources.md`）

页面共引用 955 个未存档资源，绝大多数是**老站当年的动作链接和被爬虫漏掉的图片**：

| 类别 | 数量 | 说明 |
| --- | --- | --- |
| 相册动作链接 | 513 | `addfav.php?pid=…` 等，点了才有页面，从未被存档 |
| 论坛动作/主题链接 | 263 | 未抓到的主题页、发帖/日历等 action |
| 相册图片 | 115（102 缩略图 + 13 原图） | 列表页里大量缩略图没被爬 |
| 站点根 | 25 | 其他 `com_*` 内容/组件页 |
| 乐队指挥页 | 17 | **4 个子页面 + 13 张图片全部缺失** → 只能占位 |
| 模板/主题图片 | 17 | 模板背景、论坛按钮等 |
| 后台 | 5 | 后台登录模板资源 |

**结构性缺失**：相册原图（大图）和多数缩略图当年没被爬，这是 Wayback 的覆盖问题，不是抓取失败。
阶段 3 用统一占位图 + "原图缺失"提示处理。

## 四、踩坑记录

1. **`&amp;` 实体坑**（本次最大问题）：Wayback 存的老站 URL 里 query 分隔符是字面量 `&amp;`。
   第一次按 `&` 抓，15 个 `displayimage.php` 页全 404；改回 `&amp;` 后全部 200。
   脚本已自动为这类 URL 选实体形式（manifest 的 `url` 仍存可读的 `&` 形式）。
2. **端口 8081 + CDX**：必须 wildcard 且不能加 `matchType`，否则查不到（上一轮已记录）。
3. **重复路径**：`cpg/` 与 `cpg/?`、`cpg/index.php` 与 `cpg/index.php?` 落同一文件，内容差异几 KB，
   以最后抓到的为准。如果需要严格区分，阶段 3 再补。

## 五、对阶段 3 的意义

- 站点的**结构、导航、栏目、正文、论坛版面、相册分类**都齐了，可以按真实内容复刻，不需要大面积编造。
- 模板与主题资源（Mambo `mambocn_blue`、SMF `classic`、CPG `water_drop`）只拿到 CSS 与少量图标，
  **布局要按 HTML 结构+CSS 重建**；缺的背景图/按钮用近似占位。
- 4 个乐队指挥子页、相册大图、论坛多数主题页 → 按用户规则用占位符。
- 首页基准时间 2006-11-24；相册内容可到 2006-12-03，差异主要是"最新上传"列表。
