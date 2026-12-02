# THUMBWeb

清华大学军乐队（THUMB）**2006 年老官网**的复刻项目。

- 原站：`http://www.thumb.org.cn`（实际入口 `www.thumb.org.cn:8081/thumb/`），域名已被占用，原站不可访问。
- 复刻依据：Internet Archive Wayback Machine 在 2006-10-23 ~ 2006-12-03 的抓取
  （200 captures / 121 unique URL；Mambo 主站 + SMF 1.0.3 论坛 + Coppermine 相册）。
- 交付：纯前端复刻站（Vite 7 + 原生 JS），静态托管即可。

**在线演示：<https://danieltoraji.github.io/THUMBWeb/>** ·
**GitHub：<https://github.com/Danieltoraji/THUMBWeb>** ·
[![Deploy to GitHub Pages](https://github.com/Danieltoraji/THUMBWeb/actions/workflows/deploy.yml/badge.svg)](https://github.com/Danieltoraji/THUMBWeb/actions/workflows/deploy.yml)

## 目录

```
site/                    复刻站点（pnpm dev / build / preview），路由见 site/README.md
HistoricalRecord/        历史资料仓库
  snapshots/mirror/      Wayback 抓取的原始字节（112 文件，约 1.6 MB）
  notes/                 页面清单、缺失清单、内容底稿、模板结构、复刻截图
  phase1_env/            环境核查报告
tools/                   抓取 / 分析 / 数据导出 / 占位图脚本
AGENTS.md                项目长期记忆（阶段、决策、坑）
```

## 快速开始

```bash
cd site
pnpm install
pnpm dev        # http://127.0.0.1:5173
pnpm build      # 产物在 site/dist/
pnpm preview    # 预览构建产物
```

> 抓取/导出脚本需要本地代理（直连 archive.org 被 DNS 污染）与 Python：
> `python tools/export_site_data.py` 从存档重新生成站点数据。

## 自动部署（GitHub Pages）

- 工作流：[`.github/workflows/deploy.yml`](.github/workflows/deploy.yml)，推送到 `main` 分支后自动
  `pnpm install --frozen-lockfile` → `pnpm build` → 把 `site/dist` 发布到 GitHub Pages。
- 首次使用需在仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**。
- 部署地址：`https://<GitHub 用户名>.github.io/<仓库名>/`（Vite `base: './'`，放在子路径下也能正常加载资源）。
- 也可手动触发：Actions → Deploy to GitHub Pages → Run workflow。

## 文档

- [复刻站说明与路由表](site/README.md)
- [阶段 1 环境核查](HistoricalRecord/phase1_env/report.md)
- [阶段 2 镜像报告](HistoricalRecord/notes/mirror-run-2026-12-02.md)
- [页面清单](HistoricalRecord/notes/site-map-2006.md) · [缺失清单](HistoricalRecord/notes/missing-resources.md)
- [内容底稿](HistoricalRecord/notes/content-inventory.md) · [模板结构](HistoricalRecord/notes/template-structure.md)
- [项目记忆/决策](AGENTS.md)

## 复刻约定

文字不改写；有存档的页面/图片照原样还原，未存档的用占位图并在页面标注；
登录、注册、搜索、留言等需要后台的功能只还原界面（提交弹“演示模式”说明）。
