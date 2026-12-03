"""验证翻译抽取不会遗漏混合容器正文，也不会把代码或已有块拆坏。"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

SPEC = importlib.util.spec_from_file_location(
    "extract_and_clean", Path(__file__).with_name("02_extract_and_clean.py")
)
extractor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(extractor)


class ExtractionCoverageTest(unittest.TestCase):
    def test_mixed_containers_and_citation_are_extracted(self):
        html = """<h1 class="entry-title">Example</h1>
        <div class="entry-content">
          <ul><li>Intro <strong>vector</strong> explanation.
            <p>Existing paragraph.</p><pre><code>int x = 1;</code></pre>
          </li></ul>
          <table><tr><td>First description<br>Second description<p></p></td></tr></table>
          <font color="FF0000">%Missing lookup for lesson id 83%</font>
          <blockquote><p>A quote.</p><footer>Reader <cite>Book, 2nd edition</cite></footer></blockquote>
          <table><tr><td><b>template<class inputiterator=""> string::string(InputIterator first, InputIterator last)</class></b><p></p></td></tr></table>
        </div>"""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            raw = base / "example.html"
            raw.write_text(html)
            with patch.object(extractor, "CLEAN_DIR", base), patch.object(extractor, "EXTRACTED_DIR", base):
                extractor.clean_and_extract_page(raw, {"example.html"})
                data = json.loads((base / "example.json").read_text())
                texts = [b["en_text"] for b in data["blocks"]]
                for expected in [
                    "Intro vector explanation.",
                    "Existing paragraph.",
                    "%Missing lookup for lesson id 83%",
                    "First description Second description",
                    "Reader Book, 2nd edition",
                    "template <class InputIterator> string::string(InputIterator first, InputIterator last)",
                ]:
                    self.assertEqual(texts.count(expected), 1, expected)
                self.assertNotIn("int x = 1;", texts)
                clean = BeautifulSoup(raw.read_text(), "lxml")
                self.assertEqual(clean.select_one("pre").get_text(), "int x = 1;")
                self.assertEqual(clean.select_one("font")["color"], "FF0000")

    def test_existing_blocks_are_not_rewritten(self):
        soup = BeautifulSoup(
            '<div class="entry-content"><li data-tx-id="b7">Keep <b>this</b><p>nested</p></li>'
            '<li>New prose<p data-tx-id="b8">Old text</p></li></div>', "lxml"
        )
        before = {e["data-tx-id"]:str(e) for e in soup.select("[data-tx-id]")}
        extractor.normalize_inline_runs(soup, soup.select_one(".entry-content"))
        self.assertEqual(before, {e["data-tx-id"]:str(e) for e in soup.select("[data-tx-id]")})
        self.assertEqual(soup.select("li")[1].find("p").get_text(), "New prose")


if __name__ == "__main__":
    unittest.main()
