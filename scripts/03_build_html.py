#!/usr/bin/env python3
"""Build local interactive HTML pages and index.html from cleaned templates & extracted translations."""

import html as html_lib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup

from code_comments import CommentTranslations

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "cleaned_html"
EXTRACTED_DIR = BASE_DIR / "extracted"
OUT_DIR = BASE_DIR / "tutorials"
MANIFEST_PATH = BASE_DIR / "manifest.json"
INDEX_PATH = BASE_DIR / "index.html"
SUPPLEMENT_DIR = BASE_DIR / "supplements"

# 首页和课程页共用仓库入口，内嵌图标兼容离线阅读。
GITHUB_LINK = """<a class="local-github-link" href="https://github.com/learncpp-zh/learncpp" target="_blank" rel="noopener noreferrer" title="GitHub 仓库" aria-label="GitHub 仓库（新标签页打开）">
        <svg width="20" height="20" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true" focusable="false">
          <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/>
        </svg>
      </a>"""



THEME_BUTTON = """<button id="local-theme-toggle" class="local-btn" type="button" title="切换到深色模式" aria-label="切换到深色模式">
        <svg class="local-theme-moon" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
        <svg class="local-theme-sun" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>
      </button>"""


# 首页与教程页共用返回顶部按钮，图标无需外部资源。
TO_TOP_BUTTON = """<button id="local-to-top" type="button" title="返回顶部" aria-label="返回顶部" hidden>
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m6 10 6-6 6 6M12 4v16"/></svg>
  </button>"""


def translated_article(fname, lesson_titles, comment_translations):
    clean_path = CLEAN_DIR / fname
    ext_path = EXTRACTED_DIR / (Path(fname).stem + ".json")
    if not clean_path.exists() or not ext_path.exists():
        return None, 0, 0

    ext = json.loads(ext_path.read_text(encoding="utf-8"))
    soup = BeautifulSoup(clean_path.read_text(encoding="utf-8"), "lxml")

    zh_map = {b["id"]: b["zh_html"] for b in ext["blocks"] if b.get("zh_html")}
    for el in soup.find_all(attrs={"data-tx-id": True}):
        tx_id = el["data-tx-id"]
        if tx_id in zh_map:
            frag = BeautifulSoup(zh_map[tx_id], "lxml")
            el.clear()
            # Unwrap body/html added by lxml parser
            body = frag.body or frag
            for child in list(body.contents):
                el.append(child)

    # 原始代码模板保持英文，仅在生成页面时应用已审译的说明性注释。
    (comment_translations or CommentTranslations()).apply(soup)

    # 仅替换与目标课程原始标题一致的完整链接，避免改变自定义链接文字。
    for link in soup.select('.entry-content a[href]'):
        target = unquote(urlsplit(link['href']).path).rsplit('/', 1)[-1]
        lesson = lesson_titles.get(target)
        if not lesson or len(link.contents) != 1 or not isinstance(link.contents[0], str):
            continue
        match = re.fullmatch(r'\s*([A-Za-z0-9]+\.[\dx]+)\s*[-–—]+\s*(.*?)\s*', link.string)
        if not match:
            continue
        def normalize(text):
            text = re.sub(r'\s+', ' ', text).strip().casefold().replace('（', '(').replace('）', ')')
            return re.sub(r'\b([a-z]{4,}?)(?:es|s)\b', r'\1', text)

        if normalize(match[1]) == normalize(lesson['number']) and normalize(match[2]) == normalize(lesson['original']):
            link.string.replace_with(lesson['translated'])

    # Remove "Back to table of contents" (.nav-button-index) from footer nav
    for idx_btn in soup.select(".nav-button-index"):
        parent_a = idx_btn.find_parent("a")
        if parent_a:
            parent_a.decompose()
        else:
            idx_btn.decompose()

    return soup, len(zh_map), ext["block_count"]


def merged_body(lesson):
    """保留第一篇原有锚点；后续篇以衔接标题的 id 区分同名小节和答案。"""
    bodies = []
    for index, name in enumerate(lesson['parts']):
        part = BeautifulSoup((SUPPLEMENT_DIR / name).read_text(encoding='utf-8'), 'lxml').body
        prefix = ''
        anchor = ''
        if index:
            anchor = part.find(recursive=False)['id']
            prefix = anchor + '-'
            for i, heading in enumerate(part.select('.cpp-section')[1:]):
                heading['id'] = f'{prefix}sec-{i}'
            for answer in part.select('.wpsolution'):
                answer['id'] = prefix + answer['id']
            for link in part.select('.solution_link_show'):
                link['onclick'] = link['onclick'].replace('cpp_solution_id_', prefix + 'cpp_solution_id_')
        bodies.append(part.decode_contents())
        if name != lesson['filename']:
            # 离线书签也能跳到原来的小节；不把旧页重复收进目录或搜索。
            target = lesson['filename']
            href = target + ('#' + anchor if anchor else '')
            (OUT_DIR / name).write_text(f'''<!DOCTYPE html>
<html lang="zh-CN"><meta charset="utf-8"><title>{html_lib.escape(lesson['title'])}</title>
<a href="{href}">本课已合并，点击继续阅读</a>
<script>
const link = document.querySelector('a');
if (location.hash) link.hash = '{prefix}' + location.hash.slice(1);
location.replace(link.href);
</script></html>
''', encoding='utf-8')
    return '\n'.join(bodies)


def supplement_article(lesson):
    # 中文补充课没有英文源页或待译文本块，直接套用课程外框。
    body = (merged_body(lesson) if lesson.get('parts') else
            (SUPPLEMENT_DIR / lesson['filename']).read_text(encoding='utf-8'))
    title = html_lib.escape(f"{lesson['number']} — {lesson['title']}")
    return BeautifulSoup(f'''<article class="local-article">
<h1 class="entry-title" itemprop="headline">{title}</h1>
<div class="entry-content" itemprop="articleBody">{body}</div></article>''', 'lxml')


def connect_lessons(soup, lesson, neighbors, lesson_titles):
    # 原文的翻页链接会跳过补充课。只在新课及紧邻它的原课上按目录接续。
    nav = soup.select_one('.prevnext-inline')
    if not nav:
        footer = soup.new_tag('div', attrs={'class': 'prevnext'})
        nav = soup.new_tag('div', attrs={'class': 'prevnext-inline'})
        footer.append(nav)
        soup.select_one('.entry-content').append(footer)
    for direction, label, target in zip(('next', 'prev'), ('下一页', '上一页'), neighbors):
        if not target or not (lesson.get('supplement') or target.get('supplement')):
            continue
        filename = target['filename']
        title = lesson_titles.get(filename, {}).get('translated', target['title']).split(' — ', 1)[-1]
        button = BeautifulSoup(f'''<a class="nav-link" href="{html_lib.escape(filename)}">
<div class="nav-button nav-button-{direction}"><div class="nav-button-text">
<div class="nav-button-title">{label}</div>
<div class="nav-button-lesson"><span class="nav-button-lesson-number">{target['number']}</span>{html_lib.escape(title)}</div>
</div></div></a>''', 'lxml').a
        old = nav.select_one('.nav-button-' + direction)
        if old:
            old.find_parent('a').replace_with(button)
        else:
            nav.append(button)


def build_page(fname: str, stylesheets: list[str], lesson_titles: dict, url_map: dict | None = None, comment_translations: CommentTranslations | None = None, *, lesson=None, neighbors=()) -> dict:
    supplement = bool(lesson and lesson.get('supplement'))
    if supplement:
        soup = supplement_article(lesson)
        done_b = total_b = 0
    else:
        soup, done_b, total_b = translated_article(fname, lesson_titles, comment_translations)
        if soup is None:
            return {"filename": fname, "translated": False, "progress": "0/0"}
    if supplement or any(n and n.get('supplement') for n in neighbors):
        connect_lessons(soup, lesson, neighbors, lesson_titles)

    # Ensure deterministic section IDs for anchor jumping from search & right outline
    entry_content = soup.select_one(".entry-content")
    sections = []
    if entry_content:
        headings = [
            h for h in entry_content.select("h2, h3, h4, .cpp-section")
            if h.get_text(" ", strip=True)
        ]
        for idx, h in enumerate(headings):
            if not h.get("id"):
                h["id"] = f"sec-{idx}"
            sections.append({"id": h["id"], "t": h.get_text(" ", strip=True)})

    plain_content = ""
    if entry_content:
        # Exclude prev/next nav from search content
        ec_clone = BeautifulSoup(str(entry_content), "lxml")
        for pn in ec_clone.select(".prevnext"):
            pn.decompose()
        plain_content = " ".join(ec_clone.get_text(" ", strip=True).split())

    article_html = str(soup.select_one(".local-article") or soup)
    title_el = soup.select_one("h1.entry-title")
    page_title = title_el.get_text(" ", strip=True) if title_el else fname
    fully_zh = supplement or (total_b > 0 and done_b == total_b)

    css_links = "\n  ".join(
        f'<link rel="stylesheet" href="../assets/{css}">' for css in stylesheets
    )

    orig_url = (url_map or {}).get(fname, "https://www.learncpp.com/")
    source = ('<span class="local-badge local-badge-zh" title="本站补充内容，非 LearnCpp 原文翻译">中文补充课</span>'
              if supplement else f'<a href="{html_lib.escape(orig_url)}" target="_blank" rel="noopener noreferrer">源站</a>')
    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html_lib.escape(page_title)} - Learncpp</title>
  <link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
  <script>if(localStorage.getItem("learncpp_zh_theme")==="dark")document.documentElement.classList.add("local-dark");</script>
  {css_links}
  <link rel="stylesheet" href="../assets/local_overrides.css">
</head>
<body>
  <header class="local-topbar">
    <div class="local-topbar-left">
      <button id="local-menu-toggle" class="local-btn local-menu-btn" type="button">☰ 目录</button>
      <a href="../index.html">← 返回首页</a>
    </div>
    <div class="local-topbar-center">
      <input id="local-search-input" class="local-search-input" data-root=".." type="search" placeholder="搜索文章标题或正文内容..." autocomplete="off">
      <span class="local-search-kbd">/</span>
      <div id="local-search-results" class="local-search-results"></div>
    </div>
    <div class="local-topbar-right">
      {source}
      {GITHUB_LINK}
      {THEME_BUTTON}
    </div>
  </header>
  <div class="local-layout">
    <aside id="local-sidebar-left" class="local-sidebar-left">
      <div class="local-sidebar-title">教程目录</div>
    </aside>
    <main class="local-container">
      {article_html}
    </main>
    <aside id="local-sidebar-right" class="local-sidebar-right">
      <div class="local-sidebar-title">页面目录</div>
    </aside>
  </div>
  <script src="../assets/prism.js"></script>
  <script src="../assets/toc_data.js"></script>
  <script src="../assets/local_ui.js"></script>
  {TO_TOP_BUTTON}
</body>
</html>
"""
    (OUT_DIR / fname).write_text(full_html, encoding="utf-8")
    return {
        "filename": fname,
        "title": page_title,
        "translated": fully_zh,
        "done": done_b,
        "total": total_b,
        "sections": sections,
        "content": plain_content,
    }


def build_index(manifest: dict, page_status: dict[str, dict]) -> None:
    chapters_html = []
    chapter_links = []
    for chapter_index, ch in enumerate(manifest["toc_chapters"]):
        rows = []
        number_width = 0
        for l in ch["lessons"]:
            fn = l["filename"]
            st = page_status.get(fn, {})
            is_zh = st.get("translated", False)
            display_title = st.get("title") or l["title"]
            # 将编号与标题分列，避免 13.1、13.10 等长度差异影响标题对齐。
            title_match = re.fullmatch(r"([A-Za-z0-9]+\.[A-Za-z0-9]+)\s*[-–—]+\s*(.+)", display_title)
            lesson_number = title_match[1] if title_match else l["number"]
            lesson_title = title_match[2] if title_match else display_title
            number_width = max(number_width, len(lesson_number))
            badge = (
                ''
                if is_zh
                else '<span class="local-badge local-badge-en">原文</span>'
            )
            rows.append(
                f'<li class="toc-item" data-title="{html_lib.escape(display_title.lower())} {html_lib.escape(l["title"].lower())}">'
                f'<a href="tutorials/{html_lib.escape(fn)}">'
                f'<span class="toc-lesson-number">{html_lib.escape(lesson_number)}</span>'
                f'<span class="toc-lesson-title">{html_lib.escape(lesson_title)}</span></a>'
                f'{badge}'
                f"</li>"
            )
        ch_title = html_lib.escape(ch["chapter"])
        chapter_id = f"chapter-{chapter_index}"
        chapter_links.append(f'<li><a href="#{chapter_id}">{ch_title}</a></li>')
        chapters_html.append(
            f'<section id="{chapter_id}" class="toc-chapter" style="--toc-number-width: {number_width}ch;">'
            f"<h2>{ch_title}</h2>"
            f'<ul class="toc-list">{"".join(rows)}</ul>'
            f"</section>"
        )

    total_lessons = sum(len(ch["lessons"]) for ch in manifest["toc_chapters"])
    index_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Learncpp</title>
  <link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
  <script>if(localStorage.getItem("learncpp_zh_theme")==="dark")document.documentElement.classList.add("local-dark");</script>
  <link rel="stylesheet" href="assets/local_overrides.css">
</head>
<body>
  <header class="local-topbar">
    <div class="local-topbar-left">
      <strong>Learncpp</strong>
    </div>
    <div class="local-topbar-center">
      <input id="local-search-input" class="local-search-input" data-root="." type="search" placeholder="搜索文章标题或正文内容..." autocomplete="off">
      <span class="local-search-kbd">/</span>
      <div id="local-search-results" class="local-search-results"></div>
    </div>
    <div class="local-topbar-right">
      <a href="https://www.learncpp.com/" target="_blank" rel="noopener noreferrer">源站</a>
      {GITHUB_LINK}
      {THEME_BUTTON}
    </div>
  </header>
  <div class="local-index-layout">
    <aside class="local-chapter-sidebar">
      <details id="local-chapter-menu" open>
        <summary>章节目录</summary>
        <nav aria-label="章节目录">
          <ul class="local-chapter-links">{"".join(chapter_links)}</ul>
        </nav>
      </details>
    </aside>
    <main class="local-index-wrap">
    <div class="local-index-hero">
      <div>
        <h1>Learncpp 中文教程</h1>
        <p class="local-index-subtitle">本站为 <a href="https://www.learncpp.com/" target="_blank" rel="noopener noreferrer">www.learncpp.com</a>（原作者 Alex）的非官方非营利中文译本，仅供学习使用，原文版权归原权利人所有，最新内容请访问源站</p>
      </div>
      <span class="local-index-meta">共 {len(manifest["toc_chapters"])} 章 · {total_lessons} 篇教程</span>
    </div>
    {"".join(chapters_html)}
  </main>
  </div>
  <script src="assets/local_ui.js"></script>
  {TO_TOP_BUTTON}
</body>
</html>
"""
    INDEX_PATH.write_text(index_html, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    stylesheets = manifest.get("assets", {}).get("stylesheets", [])

    lesson_titles = {}
    for chapter in manifest['toc_chapters']:
        for lesson in chapter['lessons']:
            translation = EXTRACTED_DIR / (Path(lesson['filename']).stem + '.json')
            if not translation.exists():
                continue
            blocks = json.loads(translation.read_text(encoding='utf-8'))['blocks']
            title = next((b.get('zh_html') for b in blocks if b['tag'] == 'h1' and b.get('zh_html')), None)
            if title:
                lesson_titles[lesson['filename']] = {
                    'number': lesson['number'],
                    'original': lesson['title'],
                    'translated': BeautifulSoup(title, 'lxml').get_text(' ', strip=True),
                }

    url_map = {item["filename"]: item["url"] for item in manifest.get("all_urls", [])}

    comment_translations = CommentTranslations()
    page_status = {}
    lessons = [lesson for ch in manifest['toc_chapters'] for lesson in ch['lessons']]
    by_name = {lesson['filename']: lesson for lesson in lessons}
    neighbors = {lesson['filename']: (following, previous) for previous, lesson, following in
                 zip([None] + lessons, lessons, lessons[1:] + [None])}
    filenames = {path.name for path in CLEAN_DIR.glob('*.html')}
    filenames.update(l['filename'] for l in lessons if l.get('supplement'))
    for name in sorted(filenames):
        page_status[name] = build_page(name, stylesheets, lesson_titles, url_map, comment_translations,
                                       lesson=by_name.get(name), neighbors=neighbors.get(name, ()))

    build_index(manifest, page_status)

    # Emit shared TOC data for left sidebar across all tutorial pages
    toc_data = []
    for ch in manifest["toc_chapters"]:
        lessons_data = []
        for l in ch["lessons"]:
            fn = l["filename"]
            st = page_status.get(fn, {})
            lessons_data.append(
                {
                    "num": l["number"],
                    "title": st.get("title") or l["title"],
                    "file": fn,
                    "zh": bool(st.get("translated", False)),
                }
            )
        toc_data.append({"chapter": ch["chapter"], "lessons": lessons_data})
    toc_js_path = BASE_DIR / "assets" / "toc_data.js"
    toc_js_path.write_text(
        "window.LEARNCPP_TOC = " + json.dumps(toc_data, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )

    # Emit pure-static full-text search index for all TOC lessons
    search_index = []
    for ch in manifest["toc_chapters"]:
        for l in ch["lessons"]:
            fn = l["filename"]
            st = page_status.get(fn, {})
            search_index.append(
                {
                    "f": fn,
                    "t": st.get("title") or l["title"],
                    "h": st.get("sections", []),
                    "c": st.get("content", ""),
                }
            )
    search_js_path = BASE_DIR / "assets" / "search_index.js"
    search_js_path.write_text(
        "window.LEARNCPP_SEARCH_INDEX = " + json.dumps(search_index, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )

    print(f"Built {len(page_status)} HTML pages in {OUT_DIR} and updated {INDEX_PATH}")


if __name__ == "__main__":
    main()
