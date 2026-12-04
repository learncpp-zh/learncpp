"""覆盖注释词法边界、续行和只替换注释的关键回归场景。"""

import json
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from code_comments import CommentTranslations, digest, tokenize_comments, validate_entry


class CommentTranslationTests(unittest.TestCase):
    def test_tokenizer_distinguishes_literals_and_comment_offsets(self):
        source = (
            'auto n = 1\'000; // decimal value\n'
            'const char* url = "https://example.com/*literal*/";\n'
            'const char* text = R"tag(// raw text /* remains */)tag";\n'
            'char quote = \'"\'; /* actual comment */\n'
            '// 中文和 😀 followed by a comment\n'
            'int x = 0; // final comment\n'
        )
        spans = tokenize_comments([source])[0]
        self.assertEqual(
            [span["en"] for span in spans],
            ["// decimal value", "/* actual comment */",
             "// 中文和 😀 followed by a comment", "// final comment"],
        )
        for span in spans:
            self.assertEqual(source[span["start"]:span["end"]], span["en"])

    def test_macro_and_line_splicing_comments(self):
        source = '#define N 1 // macro comment\n// continued \\\ncomment\nint x = 1;\n'
        spans = tokenize_comments([source])[0]
        self.assertEqual([span["en"] for span in spans],
                         ["// macro comment", "// continued \\\ncomment"])
        for span in spans:
            self.assertEqual(source[span["start"]:span["end"]], span["en"])

    def test_apply_preserves_code_html_escaping_and_rejects_stale_source(self):
        source = 'std::cout << "// English string"; // explain x < y\n'
        spans = tokenize_comments([source])[0]
        key = digest(spans[0]["en"])[:16]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comments.json"
            path.write_text(json.dumps({
                "version": 1,
                "entries": {key: {"en": spans[0]["en"], "zh": "// 说明 x < y", "status": "translated"}},
                "sources": {digest(source): [{"start": spans[0]["start"], "end": spans[0]["end"], "id": key}]},
            }))
            translations = CommentTranslations(path)
            soup = BeautifulSoup('<pre><code class="language-cpp"></code></pre>', "lxml")
            soup.code.append(source)
            translations.apply(soup)
            self.assertEqual(soup.pre.get_text(), 'std::cout << "// English string"; // 说明 x < y\n')
            self.assertIn("&lt;", str(soup))
            self.assertEqual(soup.code["class"], ["language-cpp"])
            with self.assertRaisesRegex(ValueError, "代码块已变化"):
                translations.translate(source.replace("cout", "cerr"))

    def test_rejects_changed_delimiters_lines_and_continuations(self):
        cases = [
            ("// comment", "代码", "起始符"),
            ("/* comment */", "/* 说明", "结束符"),
            ("// comment", "// 说明\n", "行数"),
            ("// continued \\\nline", "// 续行\n内容", "续行符"),
        ]
        for original, translated, reason in cases:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                validate_entry(digest(original)[:16],
                               {"en": original, "zh": translated, "status": "translated"})

    def test_preserved_code_requires_reason(self):
        original = "// foo();"
        key = digest(original)[:16]
        with self.assertRaisesRegex(ValueError, "说明原因"):
            validate_entry(key, {"en": original, "zh": original, "status": "preserved"})
        validate_entry(key, {"en": original, "zh": original, "status": "preserved",
                             "reason": "注释掉的代码保留原样"})


if __name__ == "__main__":
    unittest.main()
