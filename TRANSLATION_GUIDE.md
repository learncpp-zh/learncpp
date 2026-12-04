# Learncpp 中文翻译准则、术语标准与提示词规范

> 本文档作为全站（396 页 / 26,819 个文本块 / 约 51.9 万英文词）翻译的唯一权威规范，确保多批次、跨会话翻译的风格、术语与 HTML 结构完全一致。

---

## 一、 核心翻译原则

1. **忠于原意，严禁意译发挥或删改**
   - 准确传达作者（Alex）的逻辑推导、因果关系、限定条件（如 *usually*、*in most cases*、*as of C++20*、*prior to C++17*）与语气。
   - 不省略原文的补充说明、脚注感提示或反讽/幽默语气，但用符合中文技术阅读习惯的自然语序表达。
2. **面向技术开发人员，拒绝机翻腔**
   - 避免“当一个变量被实例化时，它被分配了一个内存地址”这类被动长定语，改为自然的主动/流水句：“程序运行时，每个被定义的变量都会被实例化（instantiated），即为其分配一块内存空间”。
   - 善用中文技术文档常用的连接词与节奏，保持解释清晰、干脆、不啰嗦。
3. **代码、标识符与关键字不翻译；常见概念优先使用中文**
   - 代码片段中的可执行语句、关键字（`int`, `const`, `constexpr`, `auto`, `static`, `inline`, `virtual`, `override`, `nullptr`, `sizeof`, `decltype` 等）、标准库名（`std::cout`, `std::vector`, `std::string_view`, `std::unique_ptr` 等）、编译器/IDE 名称（GCC, Clang, MSVC, Visual Studio, Code::Blocks, CMake）一律保持英文原样。
   - 代码中的自然语言说明性注释按正文同样的规范翻译；注释掉的代码、标识符、文件名、网址和工具控制指令保留，详见第九节。
   - 常见且译法明确的专业概念优先使用中文，例如函数重载、函数模板、基本类型、作用域、指针、继承和虚函数；首次在当前章节或关键定义处出现时，可附英文原词。关键字、标准库名称及容易与代码混淆的标识符仍保留英文。

---

## 二、统一术语规范（以最后确认的要求为准）

常见概念优先使用自然中文，不能把一句话拆成大量中英夹杂的词组。重要概念首次定义时，可采用“中文（英文）”；后文不必反复附英文。标题和页面目录以中文为主，代码名称保留原样。

| 英文 | 推荐中文 |
| :--- | :--- |
| statement / expression / evaluation | 语句 / 表达式 / 求值 |
| identifier / keyword / variable / object | 标识符 / 关键字 / 变量 / 对象 |
| definition / declaration / forward declaration | 定义 / 声明 / 前向声明 |
| instantiation / initialization / initializer / assignment | 实例化 / 初始化 / 初始化器 / 赋值 |
| default / copy / direct / list / value initialization | 默认初始化 / 拷贝初始化 / 直接初始化 / 列表初始化 / 值初始化 |
| narrowing conversion | 窄化转换 |
| literal / string literal | 字面量 / 字符串字面量 |
| undefined / unspecified / implementation-defined behavior | 未定义行为 / 未指定行为 / 由实现定义的行为 |
| fundamental type / compound type | 基础类型 / 复合类型 |
| signed / unsigned / overflow | 有符号 / 无符号 / 溢出（代码中的 signed、unsigned 不翻译） |
| implicit / explicit conversion | 隐式转换 / 显式转换 |
| type deduction / type alias | 类型推导 / 类型别名 |
| scope / duration / linkage | 作用域 / 存储期 / 链接性 |
| translation unit / one-definition rule | 翻译单元 / 单一定义规则（ODR） |
| header file / header guard / preprocessor macro | 头文件 / 头文件保护 / 预处理器宏 |
| lvalue / rvalue / value category | 左值 / 右值 / 值类别 |
| reference / pointer / null pointer | 引用 / 指针 / 空指针 |
| dereference / address-of | 解引用 / 取地址 |
| stack / heap / dynamic allocation | 栈 / 堆 / 动态内存分配 |
| memory leak / dangling pointer | 内存泄漏 / 悬垂指针 |
| parameter / argument | 形参 / 实参；无需区分时可用“参数” |
| pass by value / reference / address | 按值传递 / 按引用传递 / 按地址传递 |
| function overloading / overload resolution | 函数重载 / 重载决议 |
| template / function template / primary template | 模板 / 函数模板 / 主模板 |
| type / non-type template parameter | 类型模板参数 / 非类型模板参数 |
| class / struct / member / access specifier | 类 / 结构体 / 成员 / 访问说明符（关键字保持英文） |
| constructor / destructor / copy / move constructor | 构造函数 / 析构函数 / 拷贝构造函数 / 移动构造函数 |
| encapsulation / inheritance / polymorphism | 封装 / 继承 / 多态 |
| virtual / pure virtual function | 虚函数 / 纯虚函数 |
| move semantics / smart pointer / capture clause | 移动语义 / 智能指针 / 捕获子句 |
| length / capacity / index / array decay | 长度 / 容量 / 索引 / 数组退化 |
| container / iterator / view | 容器 / 迭代器 / 视图 |
| exception handler / stack unwinding | 异常处理程序 / 栈展开 |

同一个单词可能是概念，也可能是标识符，必须结合原文判断。例如变量名 `value`、`length`、`array`，类型名 `string`、`container::iterator`，文件名 `functions.php` 都不能按术语表替换。`std::any（暂无教程）` 不能改写为 `std::暂无教程（any）`。术语表用于审校参考，不用于无条件全局替换。

---

## 三、 LearnCpp 高频模块固定译法

经全站 26,772 个文本块统计，以下高频提示框与导航标签统一译法：

| 原文 | 出现次数 | 固定中文译法 |
| :--- | :---: | :--- |
| `Best practice` | 263 | `最佳实践（Best practice）` |
| `Key insight` | 179 | `核心要点（Key insight）` |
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
   - `<code>` 标签内部的可执行代码、标识符及字符串字面量不翻译，说明性注释按第九节翻译；`<a>` 标签的 `href` 属性绝对不要改动，只翻译链接文字。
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
   - <code>...</code> 标签内的可执行代码、标识符和字符串字面量严禁翻译；说明性注释按第九节翻译。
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
   - 将 `.entry-content` 及容器 `<div>` 内的裸文本自动包裹为 `<p>`，隔离 `<pre>`/`<code>` 代码块，共抽取 **396 页 / 26,772 个文本块**（主教程 356 篇共 485,012 英文词）；
   - 将站内 `learncpp.com` 链接重写为本地相对路径。
3. **预填充与协同翻译（[scripts/04_prefill_common.py](scripts/04_prefill_common.py)、[scripts/apply_translations.py](scripts/apply_translations.py)）**：
   - 预先统一填充了 2,735 处高频固定模块（`最佳实践`、`核心要点（Key insight）`、`测验时间`、`显示答案/隐藏答案`、`上一页/下一页` 等）；
   - 通过 4 个并行子 Agent + 接续翻译完成全站 396 页 / 26,772 块翻译，校验结果 `empty_blocks=0`、`dropped_tags=0`。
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


## 七、全量逐句审校与交接要求（2026-12-03）

- 按页面上下文逐块对照 `en_html` 与 `zh_html`，保留否定、条件、因果、数量、版本限定和原作者语气；不要将历史文章改写成当前技术建议。
- 先理解整句再润色。可将“考虑下面的程序”改为“请看下面的程序”，但不能为求流畅删掉实质内容。模式扫描用于寻找候选问题，不能替代逐句审校。
- `<code>` 中的可执行代码、标识符和字符串字面量必须逐字保留；说明性注释按第九节翻译。`<em>`、`<strong>` 以及裸文本中的标识符同样需要保留。对头文件使用 `&lt;iterator&gt;` 等转义，不能让它们成为 HTML 标签，也不能翻译头文件名。
- 保留链接目标、锚点、导航编号、折叠答案行为及代码块。删除与正文无关的隐藏垃圾外链时，单独记录原因，不能将有意删除伪报成结构完全一致。
- 完成一页的逐句审校后，才设置 `polished: true`，记录文件名、审阅块数、修改块数及代表性修正。该标记表示审校进度，不是无错误的保证。
- 修改结构化译文后，重建 HTML、目录和搜索索引，再检查完整性与页面交互。不要只修改生成后的网页。
- 本轮接续范围及验证结果见 `REVIEW_REPORT.md`，逐页记录见 `review/`。

## 八、全量复核后的抽取覆盖要求（2026-12-03）

- 翻译块完成率不能证明页面没有漏译；必须同时检查生成页面中未纳入翻译块的可见正文。
- 含子段落的列表项、表格单元格和引用署名也必须覆盖，代码签名与文件名按原样保留。
- 本轮重新复读全部 396 页，补入 47 块后总数为 26,819；历史章节中的 26,772 指补块前快照。
- 原文技术疑点与翻译错误分开记录，不擅自改变历史论断。全量覆盖与限制见 [FULL_REVIEW_REPORT.md](FULL_REVIEW_REPORT.md)。


## 九、代码注释翻译（2026-12-04）

本节按用户最新要求新增，取代早期“代码块内容全部不翻译”的约定：代码语句保持原样，代码中的说明性注释必须翻成中文。

- 遵循正文的忠实性与术语规范，保留条件、否定、版本、因果、数量和作者语气；例如 `increment x and y, evaluates to the right operand` 译为“递增 x 和 y，求值结果为右操作数的值”。
- 支持 `//` 单行注释和 `/* ... */` 多行注释，包括旧文章未标语言的代码块。连续多行注释须结合完整句子理解，保留换行、注释定界符和续行反斜杠。
- 保留代码中的变量名、类型名、函数名、路径、网址和程序输出字面量。不要翻译字符串里的英文，即使其内容含 `//`、`/*` 或 `*/`。
- 注释掉的代码保留原样；若其中夹有说明文字，只翻译说明。工具指令（如 `clang-format off`）、纯数值演算、纯文件名等保留，并记录原因。
- 不修订原作者的技术论断；发现可疑结论时单独记录。不能为了让例子可编译而修改故意错误的代码。
- `raw_html/`、`cleaned_html/` 保留英文存档。注释词法位置及逐条译文存放在 `code_comments.json`，由构建器应用到生成页面及搜索索引。
- 原站代码变化后，确保已安装 Node.js，并执行 `python scripts/code_comments.py --scan` 重新索引；新增条目先保持 `pending`，人工/AI 对照代码语境完成审译后再标记 `translated` 或带原因的 `preserved`。不要直接编辑生成 HTML。
- 构建后执行 `python scripts/code_comments.py --check`。校验必须证明注释外文本（包括空白、字符串与代码语句）逐字一致、注释数量与边界不变、行数不变，并确认实际页面与译文记录同步。该检查已纳入 Pages 工作流。
