"""Reproducible benchmark-data generation and timing for exact matching."""

import csv
import random
import time
from collections import defaultdict

from src.pattern_matching import (
    boyer_moore_search,
    naive_search,
    preprocess_bad_character,
    preprocess_good_suffix,
    python_find_all,
)


BASE_DISTRIBUTIONS = {
    "balanced": [25, 25, 25, 25],
    "at_rich": [40, 10, 10, 40],
    "gc_rich": [10, 40, 40, 10],
}
MATCH_LEVELS = {"none": 0, "low": 1, "high": 8}
CSV_FIELDS = [
    "text_length",
    "pattern_length",
    "composition",
    "match_level",
    "requested_matches",
    "actual_matches",
    "repeat",
    "algorithm",
    "character_comparisons",
    "preprocessing_seconds",
    "query_seconds",
    "total_seconds",
    "match_positions_zero_based",
]


def make_pattern(rng, pattern_length, weights):
    """Make a pattern without a self-overlap, for clear planted-match cases."""
    alphabet = "ACGT"

    for attempt in range(1000):
        pattern = "".join(rng.choices(alphabet, weights=weights, k=pattern_length))
        has_border = False

        for shift in range(1, pattern_length):
            if pattern[shift:] == pattern[:-shift]:
                has_border = True
                break

        if not has_border:
            return pattern

    # This fallback is only needed for exceptionally unlucky random draws.
    return "ACGT" * (pattern_length // 4) + "ACGT"[:pattern_length % 4]


def generate_controlled_dataset(
    text_length,
    pattern_length,
    composition,
    match_level,
    seed,
):
    """Generate synthetic DNA with a requested number of planted matches."""
    if composition not in BASE_DISTRIBUTIONS:
        raise ValueError("Unknown composition: " + composition)

    if match_level not in MATCH_LEVELS:
        raise ValueError("Unknown match level: " + match_level)

    if pattern_length < 1 or text_length < pattern_length:
        raise ValueError("Text length must be at least the positive pattern length.")

    rng = random.Random(seed)
    weights = BASE_DISTRIBUTIONS[composition]
    requested_matches = MATCH_LEVELS[match_level]

    maximum_planted = max(0, (text_length // (pattern_length + 1)) - 1)
    requested_matches = min(requested_matches, maximum_planted)

    text = list(rng.choices("ACGT", weights=weights, k=text_length))
    pattern = make_pattern(rng, pattern_length, weights)

    # Spread the planted occurrences so they do not overwrite one another.
    planted_positions = []

    for i in range(requested_matches):
        position = ((i + 1) * (text_length - pattern_length)) // (requested_matches + 1)
        planted_positions.append(position)
        text[position:position + pattern_length] = list(pattern)

    # Remove accidental matches outside the planted regions. Re-check after
    # every edit because changing one base can affect a nearby text window.
    for attempt in range(500):
        current_text = "".join(text)
        current_hits, unused_comparisons = naive_search(current_text, pattern)
        extra_hits = [hit for hit in current_hits if hit not in planted_positions]

        if len(extra_hits) == 0:
            break

        hit = extra_hits[0]
        safe_positions = []

        for position in range(hit, hit + pattern_length):
            overlaps_planted = False

            for planted in planted_positions:
                if planted <= position < planted + pattern_length:
                    overlaps_planted = True
                    break

            if not overlaps_planted:
                safe_positions.append(position)

        if len(safe_positions) == 0:
            # A generated pattern without a border should prevent this for
            # planted overlaps. If it occurs, keep the measured actual count.
            break

        edit_position = safe_positions[-1]
        expected_base = pattern[edit_position - hit]

        for base in "ACGT":
            if base != expected_base:
                text[edit_position] = base
                break

    final_text = "".join(text)
    actual_hits, unused_comparisons = naive_search(final_text, pattern)

    return {
        "text": final_text,
        "pattern": pattern,
        "requested_matches": requested_matches,
        "actual_hits": actual_hits,
    }


def run_benchmarks(
    output_directory="results",
    repeats=3,
    seed=42,
    text_lengths=None,
    pattern_lengths=None,
):
    """Run every controlled case and save raw and averaged CSV results."""
    if repeats < 1:
        raise ValueError("Repeats must be at least 1.")

    if text_lengths is None:
        text_lengths = [1000, 5000, 20000]

    if pattern_lengths is None:
        pattern_lengths = [6, 12]

    import os
    os.makedirs(output_directory, exist_ok=True)

    raw_rows = []
    case_number = 0

    for text_length in text_lengths:
        for pattern_length in pattern_lengths:
            for composition in BASE_DISTRIBUTIONS:
                for match_level in MATCH_LEVELS:
                    for repeat_number in range(1, repeats + 1):
                        case_seed = seed + case_number * 100 + repeat_number
                        dataset = generate_controlled_dataset(
                            text_length,
                            pattern_length,
                            composition,
                            match_level,
                            case_seed,
                        )
                        text = dataset["text"]
                        pattern = dataset["pattern"]
                        actual_hits = dataset["actual_hits"]

                        # Naive timing: there is no preprocessing stage.
                        start_time = time.perf_counter()
                        naive_hits, naive_comparisons = naive_search(text, pattern)
                        naive_query_time = time.perf_counter() - start_time

                        raw_rows.append({
                            "text_length": len(text),
                            "pattern_length": len(pattern),
                            "composition": composition,
                            "match_level": match_level,
                            "requested_matches": dataset["requested_matches"],
                            "actual_matches": len(actual_hits),
                            "repeat": repeat_number,
                            "algorithm": "Naive",
                            "character_comparisons": naive_comparisons,
                            "preprocessing_seconds": 0.0,
                            "query_seconds": naive_query_time,
                            "total_seconds": naive_query_time,
                            "match_positions_zero_based": ";".join(str(x) for x in naive_hits),
                        })

                        # Boyer-Moore preprocessing is timed separately from search.
                        prep_start = time.perf_counter()
                        bad_table = preprocess_bad_character(pattern)
                        good_table = preprocess_good_suffix(pattern)
                        preprocessing_time = time.perf_counter() - prep_start

                        query_start = time.perf_counter()
                        bm_hits, bm_comparisons = boyer_moore_search(
                            text,
                            pattern,
                            bad_table,
                            good_table,
                        )
                        bm_query_time = time.perf_counter() - query_start

                        raw_rows.append({
                            "text_length": len(text),
                            "pattern_length": len(pattern),
                            "composition": composition,
                            "match_level": match_level,
                            "requested_matches": dataset["requested_matches"],
                            "actual_matches": len(actual_hits),
                            "repeat": repeat_number,
                            "algorithm": "Boyer-Moore",
                            "character_comparisons": bm_comparisons,
                            "preprocessing_seconds": preprocessing_time,
                            "query_seconds": bm_query_time,
                            "total_seconds": preprocessing_time + bm_query_time,
                            "match_positions_zero_based": ";".join(str(x) for x in bm_hits),
                        })

                        # The built-in search is an independent correctness check only.
                        reference_hits = python_find_all(text, pattern)

                        if naive_hits != reference_hits or bm_hits != reference_hits:
                            raise AssertionError(
                                "Algorithms returned different matches for "
                                + "seed " + str(case_seed)
                            )

                    case_number += 1

    raw_path = os.path.join(output_directory, "raw_timing.csv")

    with open(raw_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(raw_rows)

    summary_rows = summarize_rows(raw_rows)
    summary_path = os.path.join(output_directory, "summary.csv")

    summary_fields = [
        "text_length",
        "pattern_length",
        "composition",
        "match_level",
        "algorithm",
        "average_actual_matches",
        "average_character_comparisons",
        "average_preprocessing_seconds",
        "average_query_seconds",
        "average_total_seconds",
        "runs",
    ]

    with open(summary_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=summary_fields)
        writer.writeheader()
        writer.writerows(summary_rows)

    return raw_path, summary_path, raw_rows, summary_rows


def summarize_rows(raw_rows):
    """Average repeated measurements for each controlled case and algorithm."""
    grouped = defaultdict(list)

    for row in raw_rows:
        key = (
            row["text_length"],
            row["pattern_length"],
            row["composition"],
            row["match_level"],
            row["algorithm"],
        )
        grouped[key].append(row)

    summary = []

    for key in sorted(grouped):
        rows = grouped[key]
        summary.append({
            "text_length": key[0],
            "pattern_length": key[1],
            "composition": key[2],
            "match_level": key[3],
            "algorithm": key[4],
            "average_actual_matches": round(
                sum(row["actual_matches"] for row in rows) / len(rows), 3
            ),
            "average_character_comparisons": round(
                sum(row["character_comparisons"] for row in rows) / len(rows), 3
            ),
            "average_preprocessing_seconds": round(
                sum(row["preprocessing_seconds"] for row in rows) / len(rows), 9
            ),
            "average_query_seconds": round(
                sum(row["query_seconds"] for row in rows) / len(rows), 9
            ),
            "average_total_seconds": round(
                sum(row["total_seconds"] for row in rows) / len(rows), 9
            ),
            "runs": len(rows),
        })

    return summary
