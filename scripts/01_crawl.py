#!/usr/bin/env python3
"""Crawl learncpp.com pages from sitemap.xml and localize core CSS/font assets."""

import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_html"
ASSETS_DIR = BASE_DIR / "assets"
MANIFEST_PATH = BASE_DIR / "manifest.json"

USER_AGENT = "LearnCppLocalStudyBot/1.0 (personal offline study)"
SITEMAP_URL = "https://www.learncpp.com/sitemap.xml"
HOME_URL = "https://www.learncpp.com/"


def fetch_bytes(url: str, retries: int = 3) -> bytes:
    """Fetch URL bytes with retry and polite User-Agent."""
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            last_err = err
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def fetch_text(url: str) -> str:
    return fetch_bytes(url).decode("utf-8", errors="replace")


def url_to_filename(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    path = parsed.path.strip("/")
    if not path:
        return "_home.html"
    safe = re.sub(r"[^a-zA-Z0-9._-]", "_", path.replace("/", "__"))
    return f"{safe}.html"


def parse_sitemap(url: str) -> list[str]:
    """Recursively parse sitemapindex or urlset into a list of unique URLs."""
    xml_text = fetch_text(url)
    root = ET.fromstring(xml_text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

    urls: list[str] = []
    # Check if sitemapindex
    sitemaps = root.findall("sm:sitemap/sm:loc", ns)
    if sitemaps:
        for loc in sitemaps:
            if loc.text:
                time.sleep(0.5)
                urls.extend(parse_sitemap(loc.text.strip()))
    else:
        for loc in root.findall("sm:url/sm:loc", ns):
            if loc.text:
                urls.append(loc.text.strip())
    return urls


def extract_toc_from_home(home_html: str) -> list[dict]:
    """Extract chapter/lesson ordering from the homepage .lessontable blocks."""
    soup = BeautifulSoup(home_html, "lxml")
    chapters = []
    for table in soup.select(".lessontable"):
        header = table.select_one(".lessontable-header")
        chapter_title = header.get_text(" ", strip=True) if header else "Other"
        lessons = []
        for row in table.select(".lessontable-row"):
            num_el = row.select_one(".lessontable-row-number")
            link_el = row.select_one(".lessontable-row-title a")
            if not link_el or not link_el.get("href"):
                continue
            href = link_el["href"].strip()
            lessons.append(
                {
                    "number": num_el.get_text(strip=True) if num_el else "",
                    "title": link_el.get_text(" ", strip=True),
                    "url": href,
                    "filename": url_to_filename(href),
                }
            )
        if lessons:
            chapters.append({"chapter": chapter_title, "lessons": lessons})
    return chapters


def localize_assets(sample_html: str) -> dict[str, str]:
    """Download core CSS and referenced font/icon files into assets/."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    soup = BeautifulSoup(sample_html, "lxml")

    skip_ids = {
        "cleantalk-public-css-css",
        "cleantalk-email-decoder-css-css",
        "wgs2-css",
        "vscf_style-css",
    }

    saved_css: list[str] = []
    for link in soup.find_all("link", rel=lambda r: r and "stylesheet" in r):
        href = link.get("href")
        link_id = link.get("id", "")
        if not href or link_id in skip_ids:
            continue
        if href.startswith("//"):
            href = "https:" + href
        if not href.startswith("http"):
            href = urllib.parse.urljoin(HOME_URL, href)

        parsed = urllib.parse.urlparse(href)
        name = Path(parsed.path).name or "style.css"
        if link_id:
            local_name = f"{re.sub(r'[^a-zA-Z0-9_-]', '_', link_id)}.css"
        else:
            local_name = name

        dest = ASSETS_DIR / local_name
        if not dest.exists():
            try:
                css_text = fetch_text(href)
                # Download url(...) assets referenced inside CSS (fonts, etc.)
                def replace_url(match: re.Match) -> str:
                    raw_u = match.group(1).strip("'\" ")
                    if raw_u.startswith("data:") or not raw_u:
                        return match.group(0)
                    abs_u = urllib.parse.urljoin(href, raw_u)
                    u_path = urllib.parse.urlparse(abs_u).path
                    font_name = Path(u_path).name
                    if not font_name:
                        return match.group(0)
                    font_dest = ASSETS_DIR / font_name
                    if not font_dest.exists():
                        try:
                            font_dest.write_bytes(fetch_bytes(abs_u))
                        except Exception:
                            return match.group(0)
                    return f"url('{font_name}')"

                css_text = re.sub(r"url\(([^)]+)\)", replace_url, css_text)
                dest.write_text(css_text, encoding="utf-8")
                time.sleep(0.3)
            except Exception as err:
                print(f"  [warn] Failed CSS {href}: {err}")
                continue
        saved_css.append(local_name)

    # Also extract inline <style> blocks from the sample page (excluding ad/cookie rules)
    inline_styles = []
    for st in soup.find_all("style"):
        txt = st.get_text()
        if txt.strip():
            inline_styles.append(txt)
    if inline_styles:
        (ASSETS_DIR / "inline_extracted.css").write_text(
            "\n\n".join(inline_styles), encoding="utf-8"
        )
        saved_css.append("inline_extracted.css")

    return {"stylesheets": saved_css}


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    print("1. Fetching homepage for TOC...")
    home_file = RAW_DIR / "_home.html"
    if home_file.exists():
        home_html = home_file.read_text(encoding="utf-8")
    else:
        home_html = fetch_text(HOME_URL)
        home_file.write_text(home_html, encoding="utf-8")

    chapters = extract_toc_from_home(home_html)
    toc_urls = {
        lesson["url"]: lesson for ch in chapters for lesson in ch["lessons"]
    }
    print(f"   Found {len(chapters)} chapter groups, {len(toc_urls)} TOC lessons.")

    print("2. Fetching sitemap.xml...")
    all_urls = parse_sitemap(SITEMAP_URL)
    seen = set()
    unique_urls = []
    for u in all_urls:
        if "/blog/wp-admin/" in u:
            continue
        if u not in seen:
            seen.add(u)
            unique_urls.append(u)
    print(f"   Found {len(unique_urls)} unique URLs in sitemap.")

    # Ensure all TOC URLs are included even if missing from sitemap
    for u in toc_urls:
        if u not in seen:
            seen.add(u)
            unique_urls.append(u)

    print("3. Crawling pages (with resume support)...")
    downloaded = 0
    skipped = 0
    failed = []

    for idx, url in enumerate(unique_urls, 1):
        fname = url_to_filename(url)
        dest = RAW_DIR / fname
        if dest.exists() and dest.stat().st_size > 1000:
            skipped += 1
            continue
        try:
            html = fetch_text(url)
            dest.write_text(html, encoding="utf-8")
            downloaded += 1
            if downloaded % 20 == 0 or idx == len(unique_urls):
                print(
                    f"   [{idx}/{len(unique_urls)}] downloaded={downloaded}, skipped={skipped}"
                )
            time.sleep(random.uniform(0.8, 1.4))
        except Exception as err:
            print(f"   [error] {url}: {err}")
            failed.append({"url": url, "error": str(err)})

    print(f"   Crawl finished: downloaded={downloaded}, skipped={skipped}, failed={len(failed)}")

    print("4. Localizing CSS & font assets...")
    # Pick a tutorial page to extract full tutorial CSS
    sample_file = None
    for ch in chapters:
        for l in ch["lessons"]:
            p = RAW_DIR / l["filename"]
            if p.exists():
                sample_file = p
                break
        if sample_file:
            break
    if not sample_file:
        sample_file = home_file

    assets_info = localize_assets(sample_file.read_text(encoding="utf-8"))
    print(f"   Localized {len(assets_info['stylesheets'])} stylesheets into assets/.")

    manifest = {
        "total_urls": len(unique_urls),
        "toc_chapters": chapters,
        "all_urls": [
            {
                "url": u,
                "filename": url_to_filename(u),
                "is_tutorial": "/cpp-tutorial/" in u,
                "in_toc": u in toc_urls,
            }
            for u in unique_urls
        ],
        "assets": assets_info,
        "failed": failed,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"5. Saved manifest to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
