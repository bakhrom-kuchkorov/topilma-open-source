"""Build the standalone HTML demo from sources and the Python vocabulary."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from topilma_matcher.normalization import (  # noqa: E402
    CATEGORIES, COLORS, LOCATIONS, _TOKENS, _STOPWORDS,
)


def vocabulary():
    return {
        "categories": CATEGORIES, "colors": COLORS, "locations": LOCATIONS,
        "tokens": _TOKENS, "stopwords": sorted(_STOPWORDS),
    }


def build():
    template = (ROOT / "demo/index.template.html").read_text(encoding="utf-8")
    js = (ROOT / "demo/matcher.js").read_text(encoding="utf-8")
    data = json.dumps(vocabulary(), ensure_ascii=False, sort_keys=True).replace("<", "\\u003c")
    if template.count("/*__MATCHER__*/") != 1 or template.count("/*__VOCAB__*/") != 1:
        raise ValueError("Template must contain exactly one of each build marker")
    return template.replace("/*__MATCHER__*/", js).replace("/*__VOCAB__*/", data)


if __name__ == "__main__":
    output = ROOT / "docs/index.html"
    expected = build()
    if "--check" in sys.argv:
        if not output.exists() or output.read_text(encoding="utf-8") != expected:
            raise SystemExit("Demo is stale. Run python demo/build_demo.py.")
        print("Demo is up to date.")
    else:
        output.parent.mkdir(exist_ok=True)
        output.write_text(expected, encoding="utf-8")
        print(f"Built {output.relative_to(ROOT)}")
