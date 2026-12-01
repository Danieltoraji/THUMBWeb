# 外部存档排查 + Wayback 实况

- 任务：用户追问"别的地方有没有"（除了已知的 Wayback 4 个首页快照）
- 日期：2026-12-02
- 结论一句话：**外部存档基本全灭；但 Wayback 自己远不止 4 个页面**——共 200 captures / 121 unique URL，
  含完整的 SMF 论坛与 Coppermine 相册，最晚抓到 2006-12-03。

## 一、外部存档排查结果

| 渠道 | 结果 |
| --- | --- |
| archive.today（archive.ph / is / li / md / vn） | 全部卡在 CAPTCHA 人机验证；headless Edge 也过不去；直连（不走代理）超时 |
| Memento TimeTravel（timetravel.mementoweb.org） | 502，服务不可用 |
| memgator（公开聚合器） | 404 |
| Common Crawl（CC-MAIN-2008-2009） | `No Captures found for: thumb.org.cn`；CC-MAIN-2012 也明确无 |
| 中国 Web 信息博物馆（www.infomall.cn） | 401 Authorization Required，服务已关闭/不对外开放 |
| archive.org 馆藏搜索（advancedsearch） | numFound = 0，除 Wayback 外没人上传过该站副本 |
| GitHub 仓库搜索 | total_count = 0 |
| Google / Bing / Yandex / 搜狗 / 360 | 均无相关结果（域名、站点标题都搜不到） |
| 百度网页搜索 | 直接跳人机验证；百度百科词条里也没有该网址 |

> 注意：Common Crawl 即使有 2008+ 的抓取，也只会是域名被侵占后的酒店站，对复刻无价值。
> 2006 年那波真站内容，公开渠道里只有 Wayback 一家留有。

## 二、Wayback 实况（比之前认知大得多）

查询方式（这是关键，见第四节）：

```
https://web.archive.org/cdx/search/cdx?url=http://www.thumb.org.cn:8081/thumb/*
  &output=json&fl=timestamp,original,statuscode,mimetype,length&limit=5000
```

**200 captures / 121 unique URL / 时间 2006-10-23 16:40:35 ~ 2006-12-03 03:45:49**，
其中 185 个 HTTP 200；HTML 163、图片 30、CSS 4、JS 2。

| 区域 | captures | 说明 |
| --- | --- | --- |
| `cpg/` | 99 | Coppermine 相册：列表页、分类、图片详情、上传/管理页、用户缩略图 |
| `forum/` | 50 | **SMF 1.0.3 论坛**：首页、版面、主题列表、登录/注册页 |
| 站点根 | 31 | 首页、各 `com_content` 内容页、RSS、搜索、联系页 |
| `administrator/` | 9 | Mambo 后台入口/`index2.php`（大概是登录页快照） |
| `images/` `templates/` | 11 | 主题图片与 RSS 小图标等 |

### 论坛（SMF 1.0.3，非先前猜的 phpBB）

- 公告条：**「THUMB网站开通，论坛开通！请大家把 www.thumb.org.cn 加入收藏」**
- 版块：本站站务（11 主题/35 帖）、军乐特快（27/88）、00级以后 新生代（8/33）、
  90-99级 响板（21/56）、80-89级 老树皮（4/28）、79级以前 年轮（0/0）
- 统计：总主题 71、总文章 240、总会员 103；footer 写 `THUMB队友论坛 © 2004, smf.cn & fmben.com`
- 2006-11-28 那次抓到的是 Apache Tomcat 错误页（当时服务挂了），其余几次是正常论坛页。

### 相册（Coppermine）

- 171 张图片 / 16 个相册 / 2 个类别 / 50 条留言 / 被查看 4108 次
- 类别与相册：`活动与主题-最新2006.10.15`（6 相册 123 图）、
  `2006.10.15活动`（36 图）、`2006年90周年队庆`（26 图）、`1990年代-昨天的故事`（45 图）、
  `1980年以前的珍贵图片资料`（7 图）、`1980年代的记忆`（0 图）、`1991年校庆百人分列式`（9 图）、
  `队员相册`（10 相册 48 图）
- 已存档的缩略图文件名能看出内容，例如：
  `队友报道.jpg`、`91年校庆（80周年）百人分列式大团圆.jpg`、`91级军乐队毕业合影1996.JPG`、
  `军乐队88年全家福.jpg`、`84年国庆之夜短号声部在广场.jpg`、`99天安门-黑管.JPG`

## 三、证据

- 论坛首页截图：`../snapshots/preview/forum-20061115.png`（2006-11-15，SMF 版面表正常渲染）
- 相册首页截图：`../snapshots/preview/cpg-20061124.png`（2006-11-24，分类与随机图片正常）
- 全量 URL 清单：`wayback-inventory-2006.md`

## 四、方法备忘（踩过的坑，阶段 2 必须记住）

1. CDX 的 `matchType=prefix` 对"带端口的 URL"**完全失效**，返回 `[]`。
   正确姿势是不加 `matchType`，直接用 wildcard：`url=http://www.thumb.org.cn:8081/thumb/*`。
2. 单 URL 同理：`url=http://www.thumb.org.cn:8081/thumb/`（不加 matchType）能返回 4 个 memento。
3. `from/to` 时间窗过滤**也查不到**这些带端口的记录（时间窗查询只回 `:80` 的 7 条），
   所以枚举真站不能靠时间窗，必须靠 wildcard + 时间戳自己筛。
4. 抓原始字节仍用 `id_`：`https://web.archive.org/web/<ts>id_/<原始URL>`；
   注意 302 链要 `-L` 跟随，论坛/相册的原始 URL 都带 `:8081`。

## 五、对阶段 2/3 的影响

- 不用再花时间找外部源，直接镜像上述 121 个 URL 即可。
- **论坛与相册都有真实内容**，不必整体占位：论坛可还原版面/主题列表，相册可还原分类与已有缩略图。
- 基准版本修正：首页最新 == `20061124145629`；全站最新 == `20061203034549`（相册图片）。
  复刻以首页 11-24 为"基准时刻"，其余更晚的抓取用来补细节。
- 登录后界面：`administrator/`、`cpg/admin.php`、论坛登录页都有快照，但**只是登录页本身**，
  没有登录后的内容。按用户规则：入口照做，登录后留空。
