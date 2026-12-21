import unittest
from dataclasses import replace
from datetime import date, datetime

from topilma_matcher import Report, compare, rank_matches
from topilma_matcher.normalization import COLORS, canonical, normalize


class MatcherTests(unittest.TestCase):
    def setUp(self):
        self.lost = Report("L1", "lost", "hamyon", "qora charm hamyon",
                           "qora", "Toshkent", date(2026, 1, 1))
        self.found = Report("F1", "found", "кошелёк", "черный кожаный кошелек",
                            "чёрный", "Ташкент", date(2026, 1, 3))

    def test_multilingual_perfect_attributes_and_date(self):
        result = compare(self.lost, self.found)
        self.assertTrue(result.eligible)
        self.assertEqual(result.score, 99.0)
        self.assertEqual(result.coverage, 100)
        self.assertEqual([f.similarity for f in result.features][:4], [1.0] * 4)

    def test_english_and_uzbek_cyrillic(self):
        lost = Report("L2", "lost", "ҳамён", "қора чарм", "қора", "Тошкент")
        found = Report("F2", "found", "wallet", "black leather", "black", "Tashkent")
        self.assertEqual(compare(lost, found).score, 85)

    def test_apostrophe_variants_and_punctuation(self):
        self.assertEqual(normalize(" KO‘ZOYNAK! "), "ko'zoynak")
        self.assertEqual(canonical("Кўк", COLORS), "blue")
        self.assertEqual(canonical("koʻk", COLORS), "blue")

    def test_category_conflict_cannot_rank(self):
        candidate = replace(self.found, category="phone")
        self.assertEqual(compare(self.lost, candidate).reason, "category_mismatch")
        self.assertEqual(rank_matches(self.lost, [candidate], min_score=0), [])

    def test_distinct_bag_categories(self):
        lost = Report("L2", "lost", "sumka")
        found = Report("F2", "found", "рюкзак")
        self.assertEqual(compare(lost, found).reason, "category_mismatch")

    def test_missing_fields_do_not_inflate_score(self):
        lost = Report("L2", "lost", "phone")
        found = Report("F2", "found", "telefon")
        result = compare(lost, found)
        self.assertEqual(result.score, 30)
        self.assertEqual(result.coverage, 30)
        self.assertEqual(rank_matches(lost, [found]), [])

    def test_color_conflict_reduces_score(self):
        result = compare(self.lost, replace(self.found, color="white"))
        self.assertEqual(result.score, 89)
        self.assertEqual(result.coverage, 100)

    def test_text_partial_overlap(self):
        result = compare(replace(self.lost, description="small wallet"),
                         replace(self.found, description="large wallet"))
        text_feature = next(f for f in result.features if f.name == "description")
        self.assertAlmostEqual(text_feature.similarity, 1 / 3)

    def test_stopwords_only_are_missing(self):
        result = compare(replace(self.lost, description="a the"),
                         replace(self.found, description="и в"))
        self.assertIsNone(result.features[1].similarity)

    def test_same_day_and_old_dates(self):
        same = replace(self.found, event_date=self.lost.event_date)
        old = replace(self.found, event_date=date(2026, 2, 1))
        self.assertEqual(compare(self.lost, same).score, 100)
        self.assertEqual(compare(self.lost, old).features[-1].similarity, 0)

    def test_found_before_lost_gets_no_date_points(self):
        old = replace(self.found, event_date=date(2025, 12, 31))
        self.assertEqual(compare(self.lost, old).features[-1].points, 0)

    def test_unknown_category_exact_only(self):
        lost = Report("L2", "lost", "custom-item")
        found = Report("F2", "found", "CUSTOM item")
        self.assertEqual(compare(lost, found).score, 30)

    def test_order_tie_break_and_limit(self):
        other = replace(self.found, report_id="F0")
        low = replace(self.found, report_id="F3", description="", color="")
        self.assertEqual(
            [r.found_id for r in rank_matches(self.lost, [low, self.found, other])],
            ["F0", "F1", "F3"],
        )
        self.assertEqual(len(rank_matches(self.lost, [other, self.found], limit=1)), 1)
        self.assertEqual(rank_matches(self.lost, [other], limit=0), [])

    def test_self_match_and_duplicate_candidates(self):
        same_id = replace(self.found, report_id=self.lost.report_id)
        self.assertEqual(compare(self.lost, same_id).reason, "same_report")
        with self.assertRaises(ValueError):
            rank_matches(self.lost, [self.found, self.found])

    def test_validation(self):
        with self.assertRaises(ValueError):
            Report("L1", "lost", "")
        with self.assertRaises(ValueError):
            Report(" ", "lost", "wallet")
        with self.assertRaises(ValueError):
            Report("L1", "unknown", "wallet")
        with self.assertRaises(ValueError):
            Report("L1", "lost", "wallet", description="x" * 501)
        with self.assertRaises(TypeError):
            Report("L1", "lost", "wallet", event_date=datetime.now())
        with self.assertRaises(ValueError):
            compare(self.found, self.lost)
        with self.assertRaises(ValueError):
            rank_matches(self.found, [])
        with self.assertRaises(ValueError):
            rank_matches(self.lost, [], min_score=float("nan"))
        with self.assertRaises(ValueError):
            rank_matches(self.lost, [], min_score=101)
        with self.assertRaises(ValueError):
            rank_matches(self.lost, [], limit=-1)

    def test_threshold_is_inclusive(self):
        lost = Report("L2", "lost", "phone")
        found = Report("F2", "found", "phone")
        self.assertEqual(len(rank_matches(lost, [found], min_score=30)), 1)
        self.assertEqual(rank_matches(lost, [found], min_score=30.01), [])


if __name__ == "__main__":
    unittest.main()
