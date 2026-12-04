"""扫描、应用和核验教程代码注释译文；英文模板与非注释代码保持不变。"""

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "code_comments.json"
TOKENIZER_PATH = ROOT / "scripts" / "comment_tokens.js"


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def tokenize_comments(sources: list[str]) -> list[list[dict]]:
    result = subprocess.run(
        ["node", str(TOKENIZER_PATH)],
        input=json.dumps(sources, ensure_ascii=False),
        text=True, capture_output=True, check=True,
    )
    return json.loads(result.stdout)


def scan_blocks(directory: Path) -> list[dict]:
    blocks = []
    for page in sorted(directory.glob("*.html")):
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "lxml")
        for index, pre in enumerate(soup.select("pre")):
            source = pre.get_text()
            if "//" in source or "/*" in source:
                blocks.append({"page": page.name, "pre": index, "source": source})
    comments = tokenize_comments([block["source"] for block in blocks])
    for block, spans in zip(blocks, comments, strict=True):
        block["comments"] = spans
    return blocks


def scan_catalog(path: Path = CATALOG_PATH) -> dict:
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    entries = {}
    sources = {}
    for block in scan_blocks(ROOT / "cleaned_html"):
        spans = []
        for token in block["comments"]:
            original = token["en"]
            key = digest(original)[:16]
            previous = old.get("entries", {}).get(key, {})
            if previous and previous["en"] != original:
                raise ValueError(f"注释 ID 冲突：{key}")
            entries[key] = previous or {"en": original, "zh": None, "status": "pending"}
            spans.append({"start": token["start"], "end": token["end"], "id": key})
        sources[digest(block["source"])] = spans
    catalog = {"version": 1, "entries": entries, "sources": sources}
    path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return catalog


def validate_entry(key: str, entry: dict) -> None:
    original, translated = entry["en"], entry.get("zh")
    if entry.get("status") not in ("translated", "preserved") or not isinstance(translated, str):
        raise ValueError(f"注释尚未审译：{key}")
    if not translated or digest(original)[:16] != key:
        raise ValueError(f"注释译文或 ID 无效：{key}")
    if entry["status"] == "preserved" and (original != translated or not entry.get("reason")):
        raise ValueError(f"保留原文的注释必须不改内容并说明原因：{key}")
    if entry["status"] == "translated" and original == translated:
        raise ValueError(f"已翻译标记与原文相同：{key}")
    if original[:2] not in ("//", "/*") or translated[:2] != original[:2]:
        raise ValueError(f"注释起始符发生变化：{key}")
    if original.count("\n") != translated.count("\n"):
        raise ValueError(f"注释行数发生变化：{key}")
    if original.count("*/") != translated.count("*/") or original.endswith("*/") != translated.endswith("*/"):
        raise ValueError(f"注释结束符发生变化：{key}")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", translated):
        raise ValueError(f"译文含异常控制字符：{key}")
    # 行尾反斜杠会改变预处理行拼接；不能因翻译新增或删除。
    for before, after in zip(original.splitlines(), translated.splitlines(), strict=True):
        if before.endswith("\\") != after.endswith("\\"):
            raise ValueError(f"注释续行符发生变化：{key}")


class CommentTranslations:
    def __init__(self, path: Path = CATALOG_PATH):
        catalog = json.loads(path.read_text(encoding="utf-8"))
        if catalog.get("version") != 1:
            raise ValueError("不支持的代码注释译文格式")
        self.entries = catalog["entries"]
        self.sources = catalog["sources"]
        for key, entry in self.entries.items():
            validate_entry(key, entry)

    def translate(self, source: str) -> str:
        if "//" not in source and "/*" not in source:
            return source
        source_id = digest(source)
        if source_id not in self.sources:
            raise ValueError("代码块已变化，请先运行 scripts/code_comments.py --scan 并审译新增注释")
        pieces = []
        cursor = 0
        for span in self.sources[source_id]:
            entry = self.entries[span["id"]]
            if not cursor <= span["start"] < span["end"] <= len(source):
                raise ValueError(f"注释位置无效：{source_id}")
            if source[span["start"]:span["end"]] != entry["en"]:
                raise ValueError(f"注释原文与代码不一致：{source_id}")
            pieces.extend((source[cursor:span["start"]], entry["zh"]))
            cursor = span["end"]
        pieces.append(source[cursor:])
        return "".join(pieces)

    def apply(self, soup: BeautifulSoup) -> None:
        for pre in soup.select("pre"):
            source = pre.get_text()
            translated = self.translate(source)
            if translated == source:
                continue
            target = pre.find("code") or pre
            if target.get_text() != source or target.find():
                raise ValueError("代码块包含额外标记，请先核对结构，不能自动覆盖")
            target.clear()
            target.append(translated)


def outside_comments(source: str, spans: list[dict]) -> list[str]:
    pieces = []
    cursor = 0
    for span in spans:
        pieces.append(source[cursor:span["start"]])
        cursor = span["end"]
    pieces.append(source[cursor:])
    return pieces


def verify_site() -> dict:
    translations = CommentTranslations()
    before = []
    after = []
    locations = []
    for page in sorted((ROOT / "cleaned_html").glob("*.html")):
        original = BeautifulSoup(page.read_text(encoding="utf-8"), "lxml").select("pre")
        built = BeautifulSoup((ROOT / "tutorials" / page.name).read_text(encoding="utf-8"), "lxml").select("pre")
        if len(original) != len(built):
            raise ValueError(f"代码块数量变化：{page.name}")
        for index, (source, target) in enumerate(zip(original, built, strict=True)):
            english, chinese = source.get_text(), target.get_text()
            if translations.translate(english) != chinese:
                raise ValueError(f"输出与注释译文不同步：{page.name} pre {index}")
            before.append(english)
            after.append(chinese)
            locations.append((page.name, index))
    tokens_before = tokenize_comments(before)
    tokens_after = tokenize_comments(after)
    for location, source, target, old, new in zip(
        locations, before, after, tokens_before, tokens_after, strict=True
    ):
        if outside_comments(source, old) != outside_comments(target, new):
            raise ValueError(f"非注释代码发生变化：{location}")
        if len(old) != len(new):
            raise ValueError(f"注释边界发生变化：{location}")
        if source.count("\n") != target.count("\n"):
            raise ValueError(f"代码行数发生变化：{location}")
    counts = Counter(entry["status"] for entry in translations.entries.values())
    return {
        "pages": len(list((ROOT / "cleaned_html").glob("*.html"))),
        "code_blocks": len(before),
        "comment_occurrences": sum(map(len, tokens_before)),
        "unique_comments": len(translations.entries),
        "status_counts": dict(counts),
        "changed_code_blocks": sum(a != b for a, b in zip(before, after, strict=True)),
        "non_comment_code_unchanged": True,
        "comment_boundaries_unchanged": True,
        "line_counts_unchanged": True,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--scan", action="store_true", help="重新索引注释，保留已存在的逐条译文")
    mode.add_argument("--check", action="store_true", help="核验已生成页面的注释及非注释代码")
    args = parser.parse_args()
    if args.scan:
        data = scan_catalog()
        print(json.dumps({"unique_comments": len(data["entries"]), "indexed_code_blocks": len(data["sources"])}, ensure_ascii=False))
    else:
        print(json.dumps(verify_site(), ensure_ascii=False, indent=2))
