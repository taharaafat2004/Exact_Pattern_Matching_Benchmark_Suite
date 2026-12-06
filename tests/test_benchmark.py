import os
import tempfile
import unittest

from src.benchmark import generate_controlled_dataset, run_benchmarks


class BenchmarkTests(unittest.TestCase):
    def test_controlled_match_counts(self):
        for composition in ["balanced", "at_rich", "gc_rich"]:
            for level, expected in [("none", 0), ("low", 1), ("high", 8)]:
                dataset = generate_controlled_dataset(
                    2000, 12, composition, level, seed=123
                )
                self.assertEqual(dataset["requested_matches"], expected)
                self.assertEqual(len(dataset["actual_hits"]), expected)

    def test_benchmark_writes_csv_files(self):
        with tempfile.TemporaryDirectory() as directory:
            raw_path, summary_path, raw_rows, summary_rows = run_benchmarks(
                output_directory=directory,
                repeats=1,
                seed=5,
                text_lengths=[100],
                pattern_lengths=[4],
            )
            self.assertTrue(os.path.exists(raw_path))
            self.assertTrue(os.path.exists(summary_path))
            self.assertEqual(len(raw_rows), 18)
            self.assertEqual(len(summary_rows), 18)


if __name__ == "__main__":
    unittest.main()
