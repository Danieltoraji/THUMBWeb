# THUMBWeb — 清华大学军乐队老官网复刻（纯前端）

复刻对象：`http://www.thumb.org.cn`（2006 年，清华大学军乐队队友的家）。
原域名已被占用，站点已无法访问；本复刻完全基于 Internet Archive Wayback Machine 的存档。

## 运行

需要 Node（仓库里用 DSH 自带运行时）与 pnpm：

```bash
cd site
pnpm install          # 首次
pnpm dev              # 开发服务器 http://127.0.0.1:5173
pnpm build            # 产物在 site/dist/
pnpm preview          # 预览构建产物 http://127.0.0.1:4173
```

> 本机直接用 DSH 运行时：
> `node "D:/DeepSeek Harness/home/dsh-runtimes/dsh-primary-runtime/dependencies/node/bin/node.exe" node_modules/vite/bin/vite.js build`
>
> `pnpm install` 已在 `pnpm-workspace.yaml` 里允许 esbuild 的构建脚本。

## 技术

- Vite 7 + 原生 JavaScript（无框架），hash 路由，纯静态；`dist/` 可直接丢到任意静态托管。
- 数据从存档 HTML 自动抽取生成：`src/data/articles.json`、`forum.json`、`gallery.json`、`site.json`
  （生成脚本：`../tools/export_site_data.py`）。
- 资源：`public/assets/` 放存档里可用的图片；缺失的用 `assets/placeholders/` 占位图。
- 三套视觉按原模板复刻：主站（Mambo `mambocn_blue`，780px、红/蓝配色）、
  论坛（SMF `classic`，浅蓝表格）、相册（Coppermine `water_drop`，灰蓝 100% 自适应）。

## 路由

| 路径 | 页面 | 数据来源 |
| --- | --- | --- |
| `#/` | 首页（新闻两栏 + 侧栏模块） | 存档首页 |
| `#/intro` | 军乐队介绍（长文） | com_content id=13 |
| `#/news` / `#/news/:id` | THUMB 新闻列表 / 文章详情 | blogsection + 各文章 |
| `#/fund` / `#/fund/:id` | 周乃森音乐教育基金 / 章程、倡议函、捐款方式 | blogcategory |
| `#/conductors` | 乐队指挥（周乃森；4 个子页面占位） | conductor.html |
| `#/forum` | 论坛首页（6 版面、统计、信息中心） | forum/ |
| `#/forum/board/:id` | 版面主题列表 | index.php?board= |
| `#/forum/topic/:id` | 主题正文（仅 35/68/76/77 有正文，其余占位） | index.php?topic= |
| `#/forum/stats` / `#/forum/recent` | 统计资料中心 / 最新文章 | action=stats / recent |
| `#/gallery` | 相册首页（分类、相册、最新上传、留言） | cpg/ |
| `#/gallery/album/:id` | 相册图片列表（id 9–13 可还原） | thumbnails.php?album= |
| `#/gallery/pic/:album/:pos` | 图片详情 | displayimage.php |
| `#/contact` `#/register` `#/search` `#/login` | 联系 / 注册 / 搜索 / 登录（仅外观） | 对应存档页 |
| `#/about` | 关于本复刻 | 手写 |

## 复刻约定

- 文字、日期、作者、版面、主题标题、相册名与图片标题均来自存档，不改写。
- 缺存档的页面/图片 → 灰色占位图 + 原文件名标注；缺正文的主题 → 占位说明页。
- 登录、注册、搜索、留言等需要后台的功能只还原界面，提交仅弹“演示模式”提示。
- 原站瑕疵（重复 `<title>`、无 `alt`、JS 邮件混淆）按视觉等价处理，邮件地址还原为纯文本。
