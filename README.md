# Learncpp 中文教程

本项目是 [LearnCpp](https://www.learncpp.com/)（原作者 Alex）的**非官方中文译本**，使用 AI 辅助翻译、逐块审校与持续维护，支持在线阅读和离线学习。

[在线阅读](https://yihaobe.github.io/learncpp/) · [反馈问题与参与修订](https://github.com/yihaobe/learncpp/issues)

本站免费、非营利。英文原文及原站素材的版权归原权利人所有；本仓库不代表原作者，不宣称已获得额外授权，也不对原文另行授予开源许可。原文使用说明见 [LearnCpp 官方 FAQ](https://www.learncpp.com/cpp-tutorial/introduction-to-these-tutorials/)。

## 特性

- **全站完整汉化**：覆盖全站 35 个章节、356 篇主教程（以及附属页面共 396 页），遵循《[TRANSLATION_GUIDE.md](TRANSLATION_GUIDE.md)》统一术语规范，保留代码块与关键英文术语。
- **纯本地离线运行**：所有样式、字体、Prism 语法高亮与目录/搜索索引均已本地化，直接用浏览器打开 [index.html](index.html) 即可使用，无需启动后端或服务器。
- **三栏阅读体验**：左侧全站章节目录、中间 `1200px` 居中正文、右侧「页面目录」大纲联动高亮；底部精简为单行「上一页 / 下一页」导航，支持 Quiz 答案折叠交互。
- **纯静态全文搜索**：顶栏居中搜索框（快捷键 `/` 或 `⌘K`），初始化时静默异步加载全站索引，支持多关键词检索标题、小节与正文并高亮摘要。
- **CLion 风格代码高亮与深浅色主题**：支持浅色 / 深色模式平滑切换（页面跳转无闪烁），代码块采用 CLion 配色，带行号、斑马纹与右上角 `COPY` 按钮。

## 目录结构

```text
learncpp/
├── index.html              # 本地教程目录首页
├── tutorials/              # 生成的 396 个离线中文 HTML 页面
├── assets/                 # 本地化 CSS、字体、PrismJS、目录/搜索索引与交互脚本
├── raw_html/               # 原始抓取的英文 HTML 缓存
├── cleaned_html/           # 清洗去广告后的 DOM 模板
├── extracted/              # 抽取并翻译后的结构化 JSON 数据
├── scripts/                # 抓取、清洗、预填充、校验与 HTML 构建脚本
├── manifest.json           # 站点 URL 与章节目录清单
├── stats.json              # 全站章节篇数与英文字数统计
└── TRANSLATION_GUIDE.md    # 翻译准则、术语标准与项目历史汇总
```

## 使用与重建

1. **直接阅读**：在浏览器中打开 `index.html`。
2. **重新构建网页**（若修改了 `extracted/*.json` 或样式模板）：
   ```bash
   .venv/bin/python scripts/03_build_html.py
   ```

## 译文审校

译文以自然中文为主，保留代码、标识符和链接目标；必要的术语注释采用“中文（英文）”。语义审校逐块对照存档英文，不将历史文章中的技术说明擅自更新为当前建议。

2026-12-03 接续审校的范围、修复和验证结果见 [REVIEW_REPORT.md](REVIEW_REPORT.md)，逐页记录保存在 `review/`。`polished` 是审校进度标记，不代表译文不会再有错误。

随后已重新逐块复核全站 396 页，并修复抽取遗漏；最终验收及原文遗留事项见 [FULL_REVIEW_REPORT.md](FULL_REVIEW_REPORT.md)。


## GitHub Pages 部署配置

发布流程位于 `.github/workflows/pages.yml`：向 `master` 推送或手动触发后，执行回归检查、重建中文页面，再部署静态站点。构建依赖固定在 `requirements.txt`。

站点产物仅包含 `index.html`、`tutorials/` 和 `assets/`，不会把英文抓取缓存、审校 JSON 或构建脚本放入 Pages。首次启用时，在仓库 Settings → Pages 中选择 GitHub Actions 作为发布来源。

站点通过 GitHub Actions 发布；每次发布的实际结果以仓库 Actions 中该次运行状态为准。公开仓库包含已提交文件及 Git 历史，Pages 产物范围与仓库公开范围不同。
