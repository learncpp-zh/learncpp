#!/usr/bin/env python3
"""Pre-fill deterministic callout titles, solution buttons, and nav labels across all extracted JSONs."""

import json
import re
from pathlib import Path

EXT_DIR = Path(__file__).resolve().parent.parent / "extracted"

EXACT_TEXT_MAP = {
    "Best practice": "最佳实践（Best practice）",
    "Key insight": "核心要点（Key insight）",
    "Related content": "相关内容",
    "For advanced readers": "进阶阅读",
    "Quiz time": "测验时间（Quiz time）",
    "Tip": "小贴士（Tip）",
    "Warning": "注意（Warning）",
    "As an aside…": "顺带一提……",
    "As an aside...": "顺带一提……",
    "Nomenclature": "术语说明（Nomenclature）",
    "Author's note": "作者注",
    "Next lesson": "下一页",
    "Previous lesson": "上一页",
    "Back to table of contents": "返回首页",
    "No previous lesson": "没有上一页",
    "No next lesson": "没有下一页",
}


def prefill_file(path: Path) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    updated = 0
    for b in data["blocks"]:
        if b.get("zh_html"):
            continue
        en_html = b["en_html"]
        en_text = b["en_text"].strip()

        if en_text in EXACT_TEXT_MAP and "<" not in en_html:
            b["zh_html"] = EXACT_TEXT_MAP[en_text]
            updated += 1
        elif 'class="solution_link_show"' in en_html:
            zh = en_html.replace("'Show Solution'", "'显示答案'").replace("'Hide Solution'", "'隐藏答案'")
            zh = re.sub(r">Show Solution<", ">显示答案<", zh)
            b["zh_html"] = zh
            updated += 1
        elif '<span class="nav-button-lesson-number"></span>' in en_html:
            for k, v in EXACT_TEXT_MAP.items():
                if k in en_text:
                    b["zh_html"] = f'<span class="nav-button-lesson-number"></span>{v}'
                    updated += 1
                    break

    if updated:
        done = sum(1 for b in data["blocks"] if b.get("zh_html"))
        data["translated_blocks"] = done
        data["fully_translated"] = (done == data["block_count"])
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return updated


def main() -> None:
    total_updated = 0
    files_touched = 0
    for p in sorted(EXT_DIR.glob("*.json")):
        n = prefill_file(p)
        if n:
            total_updated += n
            files_touched += 1
    print(f"Pre-filled {total_updated} blocks across {files_touched} files.")


if __name__ == "__main__":
    main()
