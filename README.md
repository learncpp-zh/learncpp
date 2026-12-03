# Learncpp 中文教程

本项目是 [LearnCpp](https://www.learncpp.com/)（原作者 Alex）的**非官方中文译本**，使用 AI 辅助翻译、逐块审校与持续维护，支持在线阅读和离线学习。

[在线阅读](https://learncpp-zh.github.io/learncpp/) · [反馈问题与参与修订](https://github.com/learncpp-zh/learncpp/issues)

本站免费、非营利。英文原文及原站素材的版权归原权利人所有；本仓库不代表原作者，不宣称已获得额外授权，也不对原文另行授予开源许可。原文使用说明见 [LearnCpp 官方 FAQ](https://www.learncpp.com/cpp-tutorial/introduction-to-these-tutorials/)。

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
