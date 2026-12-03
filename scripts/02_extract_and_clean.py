#!/usr/bin/env python3
"""Clean raw HTML pages, extract translatable blocks, and compute word-count stats."""

import json
import re
import urllib.parse
from pathlib import Path

from bs4 import BeautifulSoup, Comment, Tag

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_html"
CLEAN_DIR = BASE_DIR / "cleaned_html"
EXTRACTED_DIR = BASE_DIR / "extracted"
MANIFEST_PATH = BASE_DIR / "manifest.json"
STATS_PATH = BASE_DIR / "stats.json"

AD_SELECTORS = [
    ".code-block",
    ".cf_monitor",
    "ins.adsbygoogle",
    "script",
    "noscript",
    "iframe",
    "img",
    "picture",
    "#comments",
    "#respond",
    ".comments-area",
    "[class*='wpdiscuz']",
    ".sharedaddy",
    ".jp-relatedposts",
    ".yarpp-related",
]

TRANSLATABLE_TAGS = {"h1", "h2", "h3", "h4", "h5", "p", "li", "td", "th", "blockquote", "figcaption", "footer"}
TRANSLATABLE_CLASSES = {"cpp-note-title", "nav-button-title", "nav-button-lesson"}


def url_to_filename(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    path = parsed.path.strip("/")
    if not path:
        return "_home.html"
    safe = re.sub(r"[^a-zA-Z0-9._-]", "_", path.replace("/", "__"))
    return f"{safe}.html"


def rewrite_links(root: Tag, valid_filenames: set[str]) -> None:
    """Rewrite internal learncpp.com links to local relative HTML files."""
    for a in root.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.startswith("javascript:"):
            continue
        parsed = urllib.parse.urlparse(href)
        if parsed.netloc in ("www.learncpp.com", "learncpp.com", ""):
            if parsed.path in ("", "/"):
                a["href"] = "../index.html"
                continue
            target_file = url_to_filename(href)
            if target_file in valid_filenames:
                frag = f"#{parsed.fragment}" if parsed.fragment else ""
                a["href"] = f"{target_file}{frag}"


def has_block_child(el: Tag) -> bool:
    for child in el.descendants:
        if isinstance(child, Tag) and child is not el:
            if child.name in TRANSLATABLE_TAGS or child.name == "pre":
                return True
    return False


def is_inside_pre(el: Tag) -> bool:
    return any(p.name == "pre" for p in el.parents)


def count_words(text: str) -> int:
    return len(re.findall(r"\b[a-zA-Z0-9_'-]+\b", text))


def normalize_inline_runs(soup: BeautifulSoup, content_el: Tag) -> None:
    # 列表和表格包含子段落时，裸露正文也要独立抽取，不能因跳过父块而漏译。
    INLINE_TAGS = {"a", "code", "strong", "em", "b", "i", "span", "sub", "sup", "br"}

    def is_inline_node(node) -> bool:
        if isinstance(node, Comment):
            return False
        if isinstance(node, str):
            return True
        if isinstance(node, Tag) and node.name in INLINE_TAGS:
            return not has_block_child(node) and not node.find("div")
        return False

    containers = [content_el] + [
        d for d in content_el.find_all(["div", "li", "td", "th", "blockquote"])
        if (d.name == "div" or has_block_child(d))
        and not (set(d.get("class") or []) & TRANSLATABLE_CLASSES)
        and "nav-button-lesson-number" not in (d.get("class") or [])
    ]
    for container in containers:
        if container.get("data-tx-id") or container.find_parent(attrs={"data-tx-id": True}) or is_inside_pre(container):
            continue
        # Only wrap if there is at least one non-whitespace bare string or inline child
        has_bare_text = any(
            (isinstance(c, str) and not isinstance(c, Comment) and c.strip())
            or (is_inline_node(c) and isinstance(c, Tag) and c.get_text(strip=True))
            for c in container.contents
        )
        if not has_bare_text:
            continue
        new_children = []
        buf = []
        for child in list(container.contents):
            if isinstance(child, Comment):
                continue
            if is_inline_node(child):
                buf.append(child)
            else:
                if buf and "".join(str(x) for x in buf).strip():
                    p = soup.new_tag("p")
                    for x in buf:
                        p.append(x.extract() if isinstance(x, Tag) else x)
                    new_children.append(p)
                buf = []
                new_children.append(child)
        if buf and "".join(str(x) for x in buf).strip():
            p = soup.new_tag("p")
            for x in buf:
                p.append(x.extract() if isinstance(x, Tag) else x)
            new_children.append(p)
        if new_children:
            container.clear()
            for ch in new_children:
                container.append(ch)


def clean_and_extract_page(
    raw_path: Path, valid_filenames: set[str]
) -> dict | None:
    html = raw_path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "lxml")

    title_el = soup.select_one("h1.entry-title") or soup.select_one(".entry-title") or soup.find("h1")
    content_el = soup.select_one(".entry-content")
    if not content_el:
        return None

    # Remove ads, scripts, images, comments
    for sel in AD_SELECTORS:
        for bad in content_el.select(sel):
            bad.decompose()

    # Remove empty divs left behind by ad removal
    for div in content_el.find_all("div"):
        if not div.get_text(strip=True) and not div.find(["pre", "table", "hr", "a"]):
            div.decompose()

    rewrite_links(content_el, valid_filenames)

    # 原站此函数签名把模板形参当作标签，恢复源码文字后再抽取。
    for malformed in content_el.select("b > class[inputiterator]"):
        malformed.insert_before("<class InputIterator>")
        malformed.unwrap()
    for notice in content_el.find_all("font"):
        if notice.get_text(strip=True).startswith("%Missing lookup for lesson id "):
            notice.wrap(soup.new_tag("p"))

    normalize_inline_runs(soup, content_el)

    # Build clean container
    container_soup = BeautifulSoup("<article class='local-article'></article>", "lxml")
    article = container_soup.article
    if title_el:
        title_copy = BeautifulSoup(str(title_el), "lxml").find(["h1", "h2", "div"])
        if title_copy:
            title_copy.name = "h1"
            title_copy["class"] = ["entry-title"]
            article.append(title_copy)
    article.append(content_el)

    # Tag translatable blocks
    blocks = []
    idx = 0

    def register_block(el: Tag) -> None:
        nonlocal idx
        if el.get("data-tx-id") or is_inside_pre(el):
            return
        # Skip if it contains nested translatable block tags (we'll tag children instead)
        if el.name in ("li", "td", "th", "blockquote") and has_block_child(el):
            return
        txt = el.get_text(" ", strip=True)
        if not txt:
            return
        # Skip pure code-only paragraphs if no prose
        tx_id = f"b{idx}"
        idx += 1
        el["data-tx-id"] = tx_id
        inner_html = "".join(str(c) for c in el.contents)
        blocks.append(
            {
                "id": tx_id,
                "tag": el.name,
                "words": count_words(txt),
                "en_text": txt,
                "en_html": inner_html,
                "zh_html": None,
            }
        )

    for el in article.descendants:
        if not isinstance(el, Tag):
            continue
        classes = set(el.get("class") or [])
        if el.name in TRANSLATABLE_TAGS or (classes & TRANSLATABLE_CLASSES):
            register_block(el)

    clean_path = CLEAN_DIR / raw_path.name
    clean_path.write_text(str(article), encoding="utf-8")

    # Preserve existing translations if extracted JSON already exists
    ext_name = raw_path.stem + ".json"
    ext_path = EXTRACTED_DIR / ext_name
    existing_zh = {}
    if ext_path.exists():
        try:
            old = json.loads(ext_path.read_text(encoding="utf-8"))
            for b in old.get("blocks", []):
                if b.get("zh_html"):
                    existing_zh[b["en_html"]] = b["zh_html"]
        except Exception:
            pass

    for b in blocks:
        if b["en_html"] in existing_zh:
            b["zh_html"] = existing_zh[b["en_html"]]

    total_words = sum(b["words"] for b in blocks)
    translated_count = sum(1 for b in blocks if b["zh_html"])

    payload = {
        "filename": raw_path.name,
        "title": title_el.get_text(" ", strip=True) if title_el else raw_path.stem,
        "word_count": total_words,
        "block_count": len(blocks),
        "translated_blocks": translated_count,
        "fully_translated": len(blocks) > 0 and translated_count == len(blocks),
        "blocks": blocks,
    }
    ext_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "filename": raw_path.name,
        "title": payload["title"],
        "word_count": total_words,
        "block_count": len(blocks),
    }


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    valid_filenames = {item["filename"] for item in manifest["all_urls"]}

    pages_stats = {}
    for item in manifest["all_urls"]:
        fname = item["filename"]
        if fname == "_home.html":
            continue
        raw_path = RAW_DIR / fname
        if not raw_path.exists():
            continue
        res = clean_and_extract_page(raw_path, valid_filenames)
        if res:
            pages_stats[fname] = res

    # Aggregate by TOC chapters
    chapter_stats = []
    seen_files = set()
    for ch in manifest["toc_chapters"]:
        ch_words = 0
        ch_lessons = []
        for l in ch["lessons"]:
            fn = l["filename"]
            seen_files.add(fn)
            st = pages_stats.get(fn)
            wc = st["word_count"] if st else 0
            ch_words += wc
            ch_lessons.append({"number": l["number"], "title": l["title"], "filename": fn, "words": wc})
        chapter_stats.append(
            {
                "chapter": ch["chapter"],
                "lesson_count": len(ch_lessons),
                "total_words": ch_words,
                "lessons": ch_lessons,
            }
        )

    other_pages = [
        st for fn, st in pages_stats.items() if fn not in seen_files
    ]
    total_toc_words = sum(c["total_words"] for c in chapter_stats)
    total_all_words = sum(s["word_count"] for s in pages_stats.values())

    summary = {
        "total_extracted_pages": len(pages_stats),
        "total_toc_lessons": sum(c["lesson_count"] for c in chapter_stats),
        "total_toc_words": total_toc_words,
        "total_all_words": total_all_words,
        "other_pages_count": len(other_pages),
        "chapters": chapter_stats,
    }
    STATS_PATH.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Extracted {len(pages_stats)} pages.")
    print(f"TOC lessons: {summary['total_toc_lessons']} | TOC words: {total_toc_words:,}")
    print(f"All pages words: {total_all_words:,}")
    print(f"Saved stats to {STATS_PATH}")


if __name__ == "__main__":
    main()
