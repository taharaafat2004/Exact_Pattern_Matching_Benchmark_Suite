import random
import unittest

from src.pattern_matching import (
    boyer_moore_search,
    naive_search,
    preprocess_bad_character,
    preprocess_good_suffix,
    python_find_all,
)


class PatternMatchingTests(unittest.TestCase):
    def check_both_algorithms(self, text, pattern):
        expected = python_find_all(text, pattern)
        naive_hits, unused_naive_comparisons = naive_search(text, pattern)
        bad_table = preprocess_bad_character(pattern)
        good_table = preprocess_good_suffix(pattern)
        bm_hits, unused_bm_comparisons = boyer_moore_search(
            text, pattern, bad_table, good_table
        )
        self.assertEqual(naive_hits, expected)
        self.assertEqual(bm_hits, expected)

    def test_known_answer_from_section_example(self):
        hits, comparisons = naive_search("ACGACGT", "ACGT")
        self.assertEqual(hits, [3])
        self.assertEqual(comparisons, 10)
        self.check_both_algorithms("ACGACGT", "ACGT")

    def test_overlapping_matches(self):
        self.check_both_algorithms("AAAAA", "AAA")
        self.assertEqual(naive_search("AAAAA", "AAA")[0], [0, 1, 2])

    def test_no_match(self):
        self.check_both_algorithms("ACGTACGT", "GGGG")
        self.assertEqual(naive_search("ACGTACGT", "GGGG")[0], [])

    def test_pattern_longer_than_text(self):
        self.check_both_algorithms("ACG", "ACGT")

    def test_empty_pattern(self):
        self.check_both_algorithms("ACG", "")
        self.assertEqual(naive_search("ACG", "")[0], [0, 1, 2, 3])

    def test_pattern_equals_text(self):
        self.check_both_algorithms("ACGT", "ACGT")
        self.assertEqual(naive_search("ACGT", "ACGT")[0], [0])

    def test_randomized_cross_validation(self):
        rng = random.Random(2026)

        for unused_case in range(500):
            text_length = rng.randint(0, 40)
            pattern_length = rng.randint(0, 12)
            text = "".join(rng.choices("ACGT", k=text_length))
            pattern = "".join(rng.choices("ACGT", k=pattern_length))
            self.check_both_algorithms(text, pattern)


if __name__ == "__main__":
    unittest.main()
