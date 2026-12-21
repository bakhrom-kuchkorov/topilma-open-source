# TOPILMA Matcher

An open-source Python library for suggesting possible matches between lost and found property reports. Part of the TOPILMA initiative for lost-and-found coordination in Uzbekistan.

**Status:** early prototype (0.1.0). This repository contains a reusable matching component, not a deployed lost-and-found platform.

## Features

- Deterministic ranking using category, description, color, locality and dates.
- Starter vocabulary for English, Russian and Uzbek (Latin and Cyrillic) labels and item descriptions.
- Per-feature scoring and evidence coverage so applications can explain a suggested match.
- No network requests, API keys, external services or runtime dependencies.
- Designed for synthetic or minimized, non-sensitive data.

## Quick start

Requires Python 3.10 or later.

```sh
git clone https://github.com/bakhrom-kuchkorov/topilma-open-source.git
cd topilma-open-source
python -m examples.demo
python -m unittest discover -s tests -v
```

To install locally, use `python -m pip install .`. This project is not currently published to PyPI.

```python
from datetime import date
from topilma_matcher import Report, compare, rank_matches

lost = Report(
    report_id="demo-lost",
    status="lost",
    category="hamyon",
    description="qora charm hamyon",
    color="qora",
    locality="Toshkent",
    event_date=date(2026, 1, 1),
)
found = Report(
    report_id="demo-found",
    status="found",
    category="кошелёк",
    description="черный кожаный кошелек",
    color="чёрный",
    locality="Ташкент",
    event_date=date(2026, 1, 3),
)

match = compare(lost, found)
print(match.score)                 # 99.0
print(match.coverage)              # 100
print(rank_matches(lost, [found]))  # ranked candidate list
```

The example uses invented reports. IDs are opaque internal references, not passport numbers or other identity numbers.

## Browser demo

The [standalone browser demo](docs/index.html) compares two item reports and displays the score, coverage and per-feature breakdown. Download `docs/index.html` from GitHub (use **Download raw file**) and open the downloaded file in a modern browser. No Python installation or server is required to use the HTML demo. It does not send or store input values; do not enter personal information.

The interface supports Uzbek (Cyrillic), English and Russian. The browser implements the same preliminary scoring rules in JavaScript, using vocabulary generated from the Python module. Unicode case handling is designed for these supported languages, not guaranteed to be identical for every world script. The demo compares one pair rather than a collection of candidates.

To update the demo after changing the source, run:

```sh
python demo/build_demo.py
python demo/build_demo.py --check
python -m unittest discover -s tests -v
```

Node.js is optional for using the demo but required for the JavaScript/Python parity test; that test is skipped when Node.js is unavailable.

## Scoring

| Feature | Maximum points | Method |
| --- | ---: | --- |
| Category | 30 | Exact normalized category or recognized alias |
| Description | 30 | Jaccard overlap of normalized token sets |
| Color | 10 | Exact normalized color or recognized alias |
| Locality | 15 | Exact normalized locality or recognized city alias |
| Date | 15 | Same day earns full points; decreases linearly to zero after 30 days |

The score is the sum of feature points, from 0 to 100. Missing values do not add points, and `coverage` separately indicates the total weight of available comparisons. A different category or identical report ID makes a candidate ineligible. A found event before the lost event receives no date points; this is not an automatic exclusion because reported dates may be approximate.

`rank_matches` uses a configurable minimum score (default 45) and result limit (default 20), with stable tie-breaking by report ID. The thresholds and weights are preliminary heuristics, **not calibrated probabilities**. A 99 score does not mean a 99% chance of ownership. A human review and an appropriate private verification process remain necessary.

## Input contract and privacy

- Each `Report` has an opaque ID, a `lost` or `found` status and a category. Other fields are optional.
- Use only broad, non-sensitive attributes. Locality is a city or other consistent location label, not a precise personal address. Dates are dates of loss/finding rather than submission dates.
- Do not include names, phone numbers, passport numbers, identification images, payment details or other personally identifiable data in any field or public example.
- The library does not store reports, access a database, perform identity verification or send anything over the network. It does not automatically redact free text; the calling application must minimize and sanitize inputs before constructing reports.
- Review candidate data privately and do not treat a high score as permission to disclose personal information or release property.

## Limitations

The vocabulary covers a small selection of common item categories, colors, description terms and Uzbek cities. It is not a full translation or transliteration engine. Unknown categories and locations use exact normalized matching. There is no fuzzy spelling correction, geospatial distance, image matching, semantic model or trained classifier. The prototype has synthetic tests only, not a representative evaluation dataset, and is not production-ready. Generalized aliases may be ambiguous; callers should use a consistent category taxonomy. Ranking scans the supplied candidates, so large datasets need upstream filtering or indexing.

## Contributing

Suggestions, bug reports and pull requests are welcome. Please use synthetic examples only, add a regression test for behavior changes, and run the test suite before opening a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## O‘zbekcha

TOPILMA Matcher — yo‘qolgan va topilgan buyum e’lonlari o‘rtasidagi o‘xshashlikni baholaydigan ochiq kodli Python kutubxonasi. Natija ehtimollik emas, taxminiy moslik ballidir. Shaxsiy ma’lumotlarni kiritmang va buyum egasini alohida xavfsiz tartibda tekshiring.

## По-русски

TOPILMA Matcher — открытая библиотека Python для ранжирования возможных совпадений между сообщениями о потерянных и найденных вещах. Балл является эвристической оценкой, а не вероятностью или доказательством владения. Не передавайте персональные данные в библиотеку.

## License

Apache License 2.0. See [LICENSE](LICENSE).
