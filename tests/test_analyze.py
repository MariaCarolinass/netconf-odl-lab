import unittest

from scripts.analyze import summarize


class BenchmarkAnalysisTests(unittest.TestCase):
    def test_failed_put_and_skipped_get_stay_in_cycle_denominator(self):
        sample = {"run_id": "test", "utc_timestamp": "2026-12-05T00:00:00+00:00"}
        rows = [
            dict(sample, iteration="1", operation="PUT", elapsed_ms="10", success="1"),
            dict(sample, iteration="1", operation="GET", elapsed_ms="4", success="1"),
            dict(sample, iteration="2", operation="PUT", elapsed_ms="1000", success="0"),
            dict(sample, iteration="2", operation="GET", elapsed_ms="", success="0"),
        ]
        result = summarize(rows)
        self.assertEqual(result["cycles"], {
            "attempted": 2, "confirmed": 1, "incomplete": 1, "consistency": 0.5,
        })
        self.assertEqual(result["operations"]["PUT"]["mean_ms"], 10)
        self.assertEqual(result["operations"]["PUT"]["success_rate"], 0.5)
        self.assertEqual(result["operations"]["GET"]["skipped"], 1)
        self.assertEqual(result["all_operations"]["attempted"], 3)
