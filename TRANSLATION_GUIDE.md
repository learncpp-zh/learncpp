# Learncpp 中文翻译准则、术语标准与提示词规范

> 本文档作为全站（396 页 / 26,775 个文本块 / 约 51.8 万英文词）翻译的唯一权威规范，确保多批次、跨会话翻译的风格、术语与 HTML 结构完全一致。

---

## 一、 核心翻译原则

1. **忠于原意，严禁意译发挥或删改**
   - 准确传达作者（Alex）的逻辑推导、因果关系、限定条件（如 *usually*、*in most cases*、*as of C++20*、*prior to C++17*）与语气。
   - 不省略原文的补充说明、脚注感提示或反讽/幽默语气，但用符合中文技术阅读习惯的自然语序表达。
2. **面向技术开发人员，拒绝机翻腔**
   - 避免“当一个变量被实例化时，它被分配了一个内存地址”这类被动长定语，改为自然的主动/流水句：“程序运行时，每个被定义的变量都会被实例化（instantiated），即为其分配一块内存地址”。
   - 善用中文技术文档常用的连接词与节奏，保持解释清晰、干脆、不啰嗦。
3. **代码、标识符与关键字不翻译；常见概念优先使用中文**
   - 所有代码片段、关键字（`int`, `const`, `constexpr`, `auto`, `static`, `inline`, `virtual`, `override`, `nullptr`, `sizeof`, `decltype` 等）、标准库名（`std::cout`, `std::vector`, `std::string_view`, `std::unique_ptr` 等）、编译器/IDE 名称（GCC, Clang, MSVC, Visual Studio, Code::Blocks, CMake）一律保持英文原样。
   - 常见且译法明确的专业概念优先使用中文，例如函数重载、函数模板、基本类型、作用域、指针、继承和虚函数；首次在当前章节或关键定义处出现时，可附英文原词。关键字、标准库名称及容易与代码混淆的标识符仍保留英文。

---

## 二、 统一术语规范（Glossary）

下表括号中的中文是优先译法；英文供首次解释术语时参考，代码关键字和标识符除外。

### 1. 基础与语法
| 英文原文 | 推荐译法（保留术语） |
| :--- | :--- |
| statement / expression statement | statement（语句）/ expression statement（表达式语句） |
| expression / evaluation / result | expression（表达式）/ evaluation（求值）/ result（结果） |
| identifier / keyword | identifier（标识符）/ keyword（关键字） |
| variable / object | variable（变量）/ object（对象） |
| definition / declaration / forward declaration | definition（定义）/ declaration（声明）/ forward declaration（前向声明） |
| instantiation / instantiate | instantiation（实例化）/ instantiate（实例化） |
| initialization / initializer / assignment | initialization（初始化）/ initializer（初始化器）/ assignment（赋值） |
| default / copy / direct / list / value initialization | default-initialization（默认初始化）等，保留英文形式 |
| narrowing conversion | narrowing conversion（窄化转换） |
| literal / literal constant | literal（字面量）/ literal constant（字面量常量） |
| undefined behavior (UB) / unspecified / implementation-defined | undefined behavior（未定义行为，UB）/ unspecified behavior / implementation-defined behavior |

### 2. 类型、作用域与内存模型
| 英文原文 | 推荐译法（保留术语） |
| :--- | :--- |
| fundamental type / compound type | fundamental type（基本类型）/ compound type（复合类型） |
| signed / unsigned / overflow | signed（有符号）/ unsigned（无符号）/ overflow（溢出） |
| implicit / explicit type conversion | implicit conversion（隐式转换）/ explicit conversion（显式转换） |
| type deduction / type alias | type deduction（类型推导）/ type alias（类型别名） |
| scope / duration / linkage (internal / external) | scope（作用域）/ duration（存储期）/ linkage（链接性） |
| translation unit / ODR (One Definition Rule) | translation unit（翻译单元）/ ODR（单一定义规则） |
| header file / header guard | header file（头文件）/ header guard（头文件保护） |
| lvalue / rvalue / value category | lvalue / rvalue / value category（值类别，不强行意译为左值/右值） |
| reference / lvalue reference / pointer / null pointer | reference（引用）/ lvalue reference / pointer（指针）/ null pointer（空指针） |
| dereference / address-of | dereference（解引用）/ address-of（取地址） |
| stack / heap (free store) / dynamic allocation | stack（栈）/ heap（堆）/ dynamic allocation（动态内存分配） |
| memory leak / dangling pointer | memory leak（内存泄漏）/ dangling pointer（悬垂指针） |

### 3. 函数、面向对象与泛型
| 英文原文 | 推荐译法（保留术语） |
| :--- | :--- |
| parameter / argument | parameter（形参）/ argument（实参） |
| pass by value / reference / address | pass by value（按值传递）/ pass by reference（按引用传递）/ pass by address（按地址传递） |
| function overloading / overload resolution | 函数重载 / 重载决议 |
| function template / template argument deduction | 函数模板 / 模板实参推导 |
| class / struct / member / access specifier | class（类）/ struct（结构体）/ member（成员）/ access specifier（访问说明符） |
| constructor / destructor / copy constructor / move constructor | constructor（构造函数）/ destructor（析构函数）/ copy constructor / move constructor |
| encapsulation / inheritance / polymorphism | encapsulation（封装）/ inheritance（继承）/ polymorphism（多态） |
| virtual function / override / pure virtual | virtual function（虚函数）/ override / pure virtual function（纯虚函数） |
| move semantics / smart pointer / RAII | move semantics（移动语义）/ smart pointer（智能指针）/ RAII |
| lambda / capture clause | lambda / capture clause（捕获子句） |

---

## 三、 LearnCpp 高频模块固定译法

经全站 26,775 个文本块统计，以下高频提示框与导航标签统一译法：

| 原文 | 出现次数 | 固定中文译法 |
| :--- | :---: | :--- |
| `Best practice` | 263 | `最佳实践（Best practice）` |
| `Key insight` | 179 | `核心洞见（Key insight）` |
| `Related content` | 157 | `相关内容` |
| `For advanced readers` | 150 | `进阶阅读` |
| `Quiz time` | 126 | `测验时间（Quiz time）` |
| `Tip` | 106 | `小贴士（Tip）` |
| `Warning` | 87 | `注意（Warning）` |
| `As an aside…` | 67 | `顺带一提……` |
| `Nomenclature` | 30 | `术语说明（Nomenclature）` |
| `Author's note` | 高频 | `作者注` |
| `Show Solution` / `Hide Solution` | 485 | `显示答案` / `隐藏答案` |
| `Next lesson` / `Previous lesson` | 全站 | `下一页` / `上一页` |

---

## 四、 HTML 结构与排版规范

1. **严禁破坏 HTML 标签**：
   - 原文中的 `<code>...</code>`（全站共 11,159 处）、`<a href="...">...</a>`（3,508 处）、`<strong>`、`<em>`、`<span>`、`<br/>` 必须完整保留且标签闭合正确。
   - `<code>` 标签内部的代码绝对不要翻译；`<a>` 标签的 `href` 属性绝对不要改动，只翻译链接文字。
   - 遇到未转义的 C++ 头文件名（如 `<iostream>`、`<functional>`），保留为 `&lt;iostream&gt;` 或 `<code>&lt;iostream&gt;</code>`，避免被浏览器当成未知 HTML 标签吞掉。
   - 导航栏 `<span class="nav-button-lesson-number">X.Y</span>Title` 必须保留该 `<span>` 结构，仅翻译后面的课程标题。
   - 测验按钮 `<a class="solution_link_show" ... onclick="cppSolutionToggle(..., 'Show Solution', 'Hide Solution')">Show Solution</a>` 需同步把 `onclick` 参数和链接文本改为 `'显示答案', '隐藏答案'`。
2. **中英文混排空格**：
   - 中文与英文单词、数字、行内 `<code>` 之间保留一个半角空格（如：`在 <code>main</code> 函数中定义 1 个 <code>int</code> 变量`）；中文全角标点（，。：；？！、“”）前后不加额外空格。

---

## 五、 批量翻译标准提示词（Prompt）

在后续分批翻译 `extracted/<slug>.json` 时，严格按以下指令执行：

```text
你是一位精通现代 C++（C++11/14/17/20/23）与技术文档本地化的资深工程师。
请将以下 Learncpp 教程 JSON 中的待翻译块（en_html）逐条翻译为自然、流畅、专业的技术中文（zh_html）。

必须严格遵守以下规则：
1. 忠实原文：准确传达原意、限定条件与逻辑关系，不删减、不杜撰，拒绝生硬的机翻腔。
2. 保留代码与术语：
   - <code>...</code> 标签内的代码与标识符严禁翻译。
   - C++ 关键字、标准库名称、编译器/IDE 名称保持英文。
   - 常见且译法明确的专业概念优先译成中文；首次在重要定义处出现时可用“中文（英文术语）”标注。关键字、标准库名称及容易与代码混淆的标识符保留英文。
3. 完整保留 HTML 结构：
   - 保留所有 <a>、<code>、<strong>、<em>、<span>、<br/> 等标签及属性（href 等不得修改）。
   - 若为 <a class="solution_link_show">，将文本与 onclick 参数中的 'Show Solution'/'Hide Solution' 替换为 '显示答案'/'隐藏答案'。
   - 若为导航标题，保留 <span class="nav-button-lesson-number">...</span>。
4. 排版一致：中英文及行内 <code> 之间加一个半角空格；固定提示框标题遵循《TRANSLATION_GUIDE.md》第三节译法。
5. 输出格式：返回与输入 ID 严格一一对应的 JSON 对象 { "b0": "...", "b1": "..." }，不得遗漏任何 ID。
```


---

## 六、 项目决策与迭代历史汇总

本项目将 `https://www.learncpp.com/` 完整离线本地化并翻译为中文，全过程关键决策与最终定型方案如下：

### 1. 抓取、清洗与结构化翻译流水线
1. **抓取（[scripts/01_crawl.py](scripts/01_crawl.py)）**：
   - 遵循 `robots.txt` 与 `sitemap.xml` 串行抓取全部 398 个页面（含 356 篇目录主教程与 40 篇附属页面），并本地化核心 CSS、字体与 `prism.js` 到 `assets/`。
2. **清洗与抽取（[scripts/02_extract_and_clean.py](scripts/02_extract_and_clean.py)）**：
   - 剔除广告位、评论区（wpDiscuz）、图片及外部追踪脚本；
   - 将 `.entry-content` 及容器 `<div>` 内的裸文本自动包裹为 `<p>`，隔离 `<pre>`/`<code>` 代码块，共抽取 **396 页 / 26,775 个文本块**（主教程 356 篇共 485,012 英文词）；
   - 将站内 `learncpp.com` 链接重写为本地相对路径。
3. **预填充与协同翻译（[scripts/04_prefill_common.py](scripts/04_prefill_common.py)、[scripts/apply_translations.py](scripts/apply_translations.py)）**：
   - 预先统一填充了 2,735 处高频固定模块（`最佳实践`、`核心洞见`、`测验时间`、`显示答案/隐藏答案`、`上一页/下一页` 等）；
   - 通过 4 个并行子 Agent + 接续翻译完成全站 396 页 / 26,775 块翻译，校验结果 `empty_blocks=0`、`dropped_tags=0`。
4. **全站术语与双语格式统一**：
   - 确立**纯中文为主，关键术语采用 `中文（英文）` 格式**（如 `拷贝列表初始化（Copy-list-initialization）`），去掉标题中冗余的双语括号；
   - 扫描并统一中文化了正文中遗留的 `variable`（变量）、`parameter`（参数）、`argument`（实参）、`fundamental type`（基础类型）、`initialization`（初始化）、`constructor`/`destructor`（构造/析构函数）、`base/derived class`（基类/派生类）、`preprocessor macro`（预处理器宏）、`object-like/function-like macro`（类对象宏/类函数宏）等基础概念。

### 2. 本地可交互阅读器与 UI 定型（[scripts/03_build_html.py](scripts/03_build_html.py) + [assets/local_overrides.css](assets/local_overrides.css) + [assets/local_ui.js](assets/local_ui.js)）
1. **三栏文档布局**：
   - 左侧栏：全站 35 章 / 356 篇可折叠教程目录（[assets/toc_data.js](assets/toc_data.js)），自动展开并高亮当前页；
   - 中间主栏：最大宽度 `1200px`，保留原站行高与段落间距；
   - 右侧栏：「页面目录」自动提取当前页分节标题并支持平滑跳转与滚动高亮。
2. **首页与顶栏统一**：
   - 首页 [index.html](index.html) 采用统一浅灰蓝底色（`#f1f5f9`）+ 独立章节卡片（`1200px` 宽）+ 隔行高亮；
   - 顶部标题统一为 `Learncpp` 与 `Learncpp 教程目录`，副标题标明：`本站为 www.learncpp.com（原作者 Alex）的中文版本，免费非盈利，仅作个人学习之用，不得用于商业用途`；
   - 顶栏右侧提供「源站」外链（直达对应英文原网页）与纯图标深浅色切换按钮（`🌙` / `☀️`）。
3. **纯静态全文搜索（[assets/search_index.js](assets/search_index.js)）**：
   - 顶栏居中搜索框，绕过 `file://` 协议 CORS 限制，在页面初始化时通过 `requestIdleCallback` + `<script async>` 静默异步加载全站 356 篇纯文本索引（约 `3.6 MB`）；
   - 支持多词搜索、标题/小节/正文权重排序、关键词高亮摘要、`/` 或 `⌘K` 快捷键以及 `#sec-X` 锚点直达。
4. **深浅色模式与代码块/表格/提示框细节**：
   - `<head>` 顶部同步注入主题检测脚本，彻底消除深色模式下页面跳转时的白底闪烁（FOUC），点击切换时挂载 `0.3s ease` 平滑过渡；
   - 代码块采用 **CLion（IntelliJ Light / Darcula New UI）** 配色，带行号（CSS 计数器生成，复制不带行号）、斑马纹与内部右上角 `COPY` 按钮；
   - 统一修复了深暗模式下的细窄滚动条、搜索框样式、`.cpp-note` 提示框内外边距、列表缩进，以及表格外边框与深浅色对比度；
   - 底部导航精简为左右对齐的「上一页 / 下一页」单行卡片，支持 Quiz 答案「显示答案 / 隐藏答案」本地折叠交互。
