# 宏润科技 (Hongrun Technology / HR Tech) 国际 B2B 官网

本项目为宏润科技（Hongrun Technology）独立的国际 B2B 企业官网工程目录。

## 目录结构导航

- `README.md`: 本文件，项目概览与快捷导航。
- 仓库根目录直接承载静态站点文件（HTML/CSS/JS/图片/文章，GitHub Pages `legacy` 模式从 `main` 分支根目录构建；无 `src/` 子目录）。
- 现行最高执行手册：`../20260810-项目执行手册-宏润国际官网-V4.0.md`（2026-12-20 已移出公开仓库，与 `PROJECT_MASTER_MANUAL.md`、`OMNICHANNEL_SEO_GEO_AEO_SYNDICATION_SOP.md` 均位于本仓库上一级目录，严禁重新放回 `hrtech/`）。

## GitHub 与部署信息（2026-12-20 实测校正）

- **远程仓库地址**: `https://github.com/Martin-MQtech/hongrun-global-website`
- **项目可见性**: **Public（公开仓库）** — `_headers` / `_redirects` / `.htaccess` 在 GitHub Pages 下**不生效**，响应头与缓存规则均在 Cloudflare 控制台配置。
- **部署模式**: GitHub Pages (`main` 分支根目录, `legacy` build) → Cloudflare 代理（Transform Rule + HTML Edge Cache + Web Analytics）→ `https://www.hongrun1995.cn/`
- **注意**：本目录为唯一活跃官网仓库；`20260820 HONGRUN TECH/20260628 国际网站文件备份/hrtech/` 仅为备份镜像。
