# Learncpp 中文离线学习版

本项目是 [www.learncpp.com](https://www.learncpp.com/)（原作者 Alex）的中文离线本地版本，**免费非盈利，仅作个人学习之用，不得用于商业用途或公开再分发**。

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
