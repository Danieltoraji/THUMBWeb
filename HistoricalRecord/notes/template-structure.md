# 老站模板与布局结构（阶段 3 复刻依据）

> 来源：镜像里的三套模板 CSS + 页面 HTML 结构（`HistoricalRecord/snapshots/mirror/`）。
> 目标：复刻时**视觉等价**，代码可以用现代写法，但尺寸/配色/结构关系要对得上。

## 1. 总览

| 项 | 结论 |
| --- | --- |
| 时代 | 2006 年，**1024×768** 主流分辨率；设计按 800×600 也能看 |
| 主站 | Mambo CMS + `mambocn_blue` 模板，**固定 780px 居中**，GB2312 |
| 论坛 | SMF 1.0.3 + `classic` 主题，**固定 780px**，GB2312 |
| 相册 | Coppermine + `water_drop` 主题，**100% 自适应**（20px 外边距），UTF-8 |
| 通用字体 | `Tahoma / Trebuchet MS / Verdana / Arial, sans-serif`，正文 12px（部分 9pt） |
| 通用配色 | 蓝白主题；主站红字（#B90101）+ 深蓝标题，论坛浅蓝表头，相册灰蓝 |

## 2. Mambo 主站（`templates/mambocn_blue/`）

### 2.1 布局

```
┌────────────────── 780px 居中（bgcolor #FFFFFF）──────────────────┐
│  [logo top_logo.gif ← 缺失占位]              [banner ← 缺失占位]  │
│  2006-11-24                     [ 设为首页 ][ 联系我们 ][ 加入收藏]│
│ ─────────────────────────────────────────────────────────────── │
│  您现在的位置： 首页 > …                                          │
├───────────────┬─────────────────────────────────────────────────┤
│ 左栏 182px     │ 正文区（table width≈95%）                        │
│ ┌───────────┐ │  ┌────────────────────────────────────────────┐ │
│ │ 主菜单 9 项│ │  │ contentheading：标题（蓝字 #234E97 / 浅蓝底）│ │
│ └───────────┘ │  │ 作者：xxx    2006-10-30                      │ │
│ ┌───────────┐ │  │ 正文摘要…                                    │ │
│ │ 用户登录   │ │  └────────────────────────────────────────────┘ │
│ └───────────┘ │  （首页新闻为两栏，各 50%）                      │
│ 新闻联合(RSS) │                                                  │
│ 在线调查      │                                                  │
│ 在线情况      │                                                  │
│ 计数器 ×4     │                                                  │
├───────────────┴─────────────────────────────────────────────────┤
│ 页脚：菜单重复 · 清华大学军乐队队友联络会 版权所有 · 军乐队永远大旗不倒！│
└─────────────────────────────────────────────────────────────────┘
```

- 容器：`<table width="780" border="0" align="center" cellpadding="0" cellspacing="0" bgcolor="#FFFFFF">`
- 左栏：`<table width="182">`；正文：`<table width="95%">`；顶部工具条 `width="99%"`
- 模块：`<table class="moduletable">`，标题 `th` 白字、12px 粗体、高 18px、居中
- 页面 `<body>` 额外内联样式：`margin-top:0; background-image:url(templates/.../images/bgline.gif)`（图缺失）

### 2.2 配色与字体（`template_css.css` 实测）

| 用途 | 值 |
| --- | --- |
| 正文文字 | `#B90101`（暗红） |
| 链接 hover | `#FF7A00`（橙） |
| 标题/链接深蓝 | `#052C6D`；`contentheading` 文字 `#234E97`、底色 `#F2F7FB` |
| 表格头 | `#84AEEE`；隔行 `#F3F9FF` / `#DAECFE` |
| 边框/装饰 | `#E19B9B`、`#E7AEAE`、`#C40202` |
| 正文 | `td { font: 12px Trebuchet MS, Verdana, Arial; }`（alternate 9pt） |
| 按钮 | `.button` 12px 粗体、底色 `#D4E2EC`、高 20px |

### 2.3 已丢失/未存档的模板图（需占位）

`top_logo.gif`、`top_text.gif`、`table_text.gif`、`bgline.gif`、`ad.gif`、`favicon.ico`，
以及 `images/banners/thumbBanner.gif`、`images/banners/banner-jijin.gif`（右上广告位）。
已存档可用：`template_css.css`、`images/M_images/"`rss091/10/20.gif、atom03.gif、printButton.png、`favicon.ico`（站点级）。

## 3. SMF 论坛（`forum/Themes/classic/`）

### 3.1 布局

- 整页 780px；`index.html` 里列宽为 **194px（侧栏）+ 473px（主区）**
- 顶部：`Themes/classic/images/smflogo.gif`（**缺失**）+ 导航按钮行
- 导航按钮（中文图，**已存档 6 个**，可直接复用）：
  `thumbhome.gif`（相册首页）、`album.gif`、`home.gif`（论坛首页）、`help.gif`、
  `search.gif`、`login.gif`、`register.gif`
- 主体：公告条 → 分类表头（`catbg`）→ 版面行（`windowbg2`）→ 统计/信息中心区

### 3.2 配色与字体

| 用途 | 值 |
| --- | --- |
| 分类表头 `catbg` | 背景 `#AFC6DB` + `images/catbg.gif`（**缺失**），黑字 |
| 普通行 `windowbg` | `#AFC6DB` |
| 隔行 `windowbg2` | `#F8F8F8` |
| 字体 | `verdana, arial, helvetica, sans-serif`，`small` |
| 链接 | 深蓝下划线（截图可见） |

### 3.3 资源缺口

主题图片 42 个未存档（`bar.gif`、`blank.gif`、`reply.gif`、`quote.gif`、`expand.gif`、`collapse.gif`、
`catbg.gif`、`smflogo.gif`、`on.gif`、`new.gif` 等），已存档仅 6 个中文按钮 + `off.gif` +
`linktree_side.gif` + `style.css` + `script.js`。→ 按钮用 CSS/文字或占位图，图标可近似重绘。

## 4. Coppermine 相册（`cpg/themes/water_drop/`）

### 4.1 布局

- 外层 `<table width="100%" cellpadding="20" cellspacing="20">`，内层 1px `#CCD7E0` 边框、白底卡片
- 标题：`<h1>THUMB 相册</h1>`（21px），`<h3>` slogan（12px）
- 顶部链接行：THUMB首页 · 论坛首页 · 相册首页 · 上传图片 · 登录 · 相册目录 · 最新上传 · 最新留言 ·
  热门图片 · 最高评分 · 我的最爱 · 搜索；分隔符是橙色小箭头 `orange_carret.gif`（**已存档**）
- 缩略图网格：**100×75**，每行 4 个（`width="25%"`）

### 4.2 配色与字体

| 用途 | 值 |
| --- | --- |
| body | 背景图 `images/bg.gif`（**缺失**）+ 底色 `#F2F5F7`；文字 `#000666`；12px Trebuchet MS |
| 表头 `tableh1` | 底 `#8AA5B5`、白字 |
| 内容 `tableb` | 底 `#F2F5F7` |
| 边框 | `#CCD7E0`、`#CBD7DE`、`#D1D7DC` |
| 链接 hover | `#0033CC` |
| 页脚 | `.footer` 9px |

### 4.3 资源缺口

`bg.gif`、`bg.gif` 类背景、评分星 `rating0-5.gif`、翻页 `next.gif/prev.gif`、表情 `smiles/*`、
`spacer.gif`、`thumb_nopic.jpg` 等 60+ 未存档；已存档 `style.css`、`scripts.js`、`orange_carret.gif`
与 10 张相册缩略图。

## 5. 页面尺寸与复刻假设

- **目标视口**：1024×768（老站基准）；内容固定 780px，两侧各约 120px 留白。
- 主站/论坛：`max-width: 780px; margin: 0 auto;` 最忠实。
- 相册：宽度随窗口（100%）+ 20px 间距；在 1024 视口下约 900–960px 内容区。
- 字号：正文 12px、小字 9–10px、相册 h1 21px；行高紧凑（≈1.4）。
- 颜色/间距直接取自上面的 CSS 值，不做"现代化美化"。

## 6. 复刻工程建议

1. **编码**：主站/论坛原文 GB2312 → 统一转 UTF-8（已提取的 `pages-text/` 已是 UTF-8）。
2. **布局**：不复刻 `<table>`，用 `max-width:780px` 容器 + CSS grid/flex 映射原表格结构；
   视觉上的表格感（边框、底色）用 CSS 还原。
3. **三套"子站"分治**：主站 / 论坛 / 相册 各自一套布局组件，共用一个顶部导航（栏目名与原站一致）。
4. **资源占位**：`public/placeholders/` 按原图尺寸生成灰色占位（logo 194×?、banner、缩略图 100×75、
   原图 1024×768），并加 `alt` 说明原始文件名。
5. **原站瑕疵**：`<title>` 重复、图片缺 `alt`、邮件地址 JS 混淆 —— 复刻时视觉等价即可；
   邮件地址以纯文本呈现（`thumblq@yahoo.com.cn`）。
6. **登录/后台**：只做登录页外观（主站登录框、论坛 login/register、相册 login），提交后停留在"演示模式"提示。
