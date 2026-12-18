import unittest
from analysis import demo, prepare, compare


class AnalysisTests(unittest.TestCase):
    def test_outlier_and_totals(self):
        raw = demo()
        clean = prepare(raw)
        self.assertNotIn(0, clean.index)
        row = clean.iloc[0]
        self.assertEqual(row.total, row.likes + row.comments + row.shares)

    def test_comparisons(self):
        clean = prepare(demo())
        clean.loc[clean.content_type == "video", "total"] += 1000
        result, pairs = compare(clean)
        self.assertLess(result["p_value"], 0.001)
        self.assertEqual(len(pairs), 6)
        self.assertTrue((pairs.low <= pairs.high).all())

    def test_missing_format(self):
        clean = prepare(demo())
        with self.assertRaises(ValueError):
            compare(clean[clean.content_type != "image"])
