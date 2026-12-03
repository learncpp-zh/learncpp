#!/usr/bin/env python3
"""Apply validated block translations to an extracted/<slug>.json file."""

import json
import re
import sys
from pathlib import Path

EXT_DIR = Path(__file__).resolve().parent.parent / "extracted"


def count_tag(html: str, tag: str) -> int:
    return len(re.findall(rf"<{tag}\b", html, re.I))


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: apply_translations.py <json_filename> <translations_json_path>")
        sys.exit(1)

    target_name = sys.argv[1]
    if not target_name.endswith(".json"):
        target_name += ".json"
    target_path = EXT_DIR / target_name
    tx_path = Path(sys.argv[2])

    data = json.loads(target_path.read_text(encoding="utf-8"))
    tx_map = json.loads(tx_path.read_text(encoding="utf-8"))

    warnings = []
    applied = 0
    for b in data["blocks"]:
        bid = b["id"]
        if bid not in tx_map:
            continue
        zh = tx_map[bid]
        if not isinstance(zh, str) or not zh.strip():
            warnings.append(f"{bid}: empty translation")
            continue
        for tag in ("code", "a"):
            en_c = count_tag(b["en_html"], tag)
            zh_c = count_tag(zh, tag)
            if en_c != zh_c:
                warnings.append(f"{bid}: <{tag}> count mismatch (en={en_c}, zh={zh_c})")
        b["zh_html"] = zh
        applied += 1

    done = sum(1 for b in data["blocks"] if b.get("zh_html"))
    data["translated_blocks"] = done
    data["fully_translated"] = (done == data["block_count"])
    target_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{target_name}: applied={applied}, total_done={done}/{data['block_count']}")
    if warnings:
        print("WARNINGS:", "; ".join(warnings[:10]))


if __name__ == "__main__":
    main()
