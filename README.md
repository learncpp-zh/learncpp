# Learncpp 中文教程

本项目是 [LearnCpp](https://www.learncpp.com/)（原作者 Alex）的**非官方中文译本**，使用 AI 辅助翻译、逐块审校与持续维护，支持在线阅读和离线学习。

[在线阅读](https://learncpp-zh.github.io/learncpp/) · [反馈问题与参与修订](https://github.com/learncpp-zh/learncpp/issues)

本站免费、非营利。英文原文及原站素材的版权归原权利人所有；本仓库不代表原作者，不宣称已获得额外授权，也不对原文另行授予开源许可。原文使用说明见 [LearnCpp 官方 FAQ](https://www.learncpp.com/cpp-tutorial/introduction-to-these-tutorials/)。

## 使用与重建

1. **直接阅读**：在浏览器中打开 `index.html`。
2. **重新构建网页**（若修改了 `extracted/*.json`、中文补充课或样式模板）：
   ```bash
   .venv/bin/python scripts/03_build_html.py
   ```

第 18.5 至 18.x、19.6 至 19.x 及[第 29 章：多线程编程](tutorials/supplement-29-1.html)是本站编写的中文补充课，并非 LearnCpp 原文翻译。第 29 章包含 18 节正文和[章末测验](tutorials/supplement-29-x.html)，示例以 C++17 为基线，另行标注 C++20 特性。[文件处理实践](tutorials/supplement-29-18.html)复用第 29.8 课的阻塞队列和第 29.14 课的线程池。

正文保存在 `supplements/`，课程顺序、编号和标题由 `manifest.json` 的 `toc_chapters` 中标有 `supplement: true` 的条目指定。构建时会自动接续相邻原课的翻页链接，并更新首页、侧栏与全文搜索。请勿直接修改生成的 `tutorials/` 页面。运行 `.venv/bin/python -m unittest discover -s scripts -p test_supplements.py` 可在临时目录验证课程衔接、搜索和测验。
