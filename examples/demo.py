"""Synthetic examples only; run from the repository root as a module."""

from datetime import date

from topilma_matcher import Report, rank_matches

lost = Report("demo-lost", "lost", "hamyon", "qora charm hamyon",
              "qora", "Toshkent", date(2026, 1, 1))

found = [
    Report("demo-A", "found", "wallet", "black leather wallet",
           "black", "Tashkent", date(2026, 1, 3)),
    Report("demo-B", "found", "кошелек", "коричневый кошелек",
           "коричневый", "Самарканд", date(2026, 1, 4)),
    Report("demo-C", "found", "phone", "black phone",
           "black", "Tashkent", date(2026, 1, 3)),
]

if __name__ == "__main__":
    for match in rank_matches(lost, found):
        print(f"{match.found_id}: {match.score:g}/100 (coverage {match.coverage}/100)")
        for feature in match.features:
            print(f"  {feature.name}: {feature.points:g}/{feature.weight}")
