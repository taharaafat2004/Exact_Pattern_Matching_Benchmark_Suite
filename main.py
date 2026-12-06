"""Command-line interface for the Exact Pattern Matching Benchmark Suite."""

import argparse
import os
import time

from src.benchmark import run_benchmarks
from src.charts import create_all_charts
from src.fasta_reader import get_record_by_id, read_fasta, validate_dna
from src.pattern_matching import (
    boyer_moore_search,
    naive_search,
    preprocess_bad_character,
    preprocess_good_suffix,
    python_find_all,
)


def run_search(args):
    records = read_fasta(args.fasta)

    if args.record:
        record = get_record_by_id(records, args.record)
    else:
        record = records[0]

    pattern = validate_dna(args.pattern)
    text = record["sequence"]

    naive_start = time.perf_counter()
    naive_hits, naive_comparisons = naive_search(text, pattern)
    naive_query_time = time.perf_counter() - naive_start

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

    reference_hits = python_find_all(text, pattern)

    if naive_hits != reference_hits or bm_hits != reference_hits:
        raise RuntimeError("The algorithms disagree with Python's reference search.")

    print("\nEXACT PATTERN MATCHING")
    print("Record:", record["id"])
    print("Text length:", len(text))
    print("Pattern:", pattern)
    print("Pattern length:", len(pattern))
    print("Matches:", len(naive_hits))
    print("Zero-based start positions:", naive_hits)
    print("One-based start positions:", [position + 1 for position in naive_hits])
    print("\nAlgorithm comparison")
    print("Algorithm       Comparisons   Preprocessing(s)   Query(s)       Total(s)")
    print("Naive           ", naive_comparisons, "       0.000000000       ",
          format(naive_query_time, ".9f"), "  ", format(naive_query_time, ".9f"))
    print("Boyer-Moore     ", bm_comparisons, "       ",
          format(preprocessing_time, ".9f"), "  ",
          format(bm_query_time, ".9f"), "  ",
          format(preprocessing_time + bm_query_time, ".9f"))
    print("\nPython str.find reference: PASS")


def run_benchmark_command(args):
    raw_path, summary_path, raw_rows, summary_rows = run_benchmarks(
        output_directory=args.output_dir,
        repeats=args.repeats,
        seed=args.seed,
    )

    chart_directory = os.path.join(args.output_dir, "charts")
    create_all_charts(summary_path, chart_directory)

    print("\nBenchmark completed successfully.")
    print("Raw measurements:", raw_path)
    print("Averaged summary:", summary_path)
    print("Charts:", chart_directory)
    print("Raw algorithm runs:", len(raw_rows))
    print("Averaged result groups:", len(summary_rows))
    print("All search results matched Python str.find.")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Compare Naive and Boyer-Moore exact DNA pattern searching."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    search_parser = subparsers.add_parser("search", help="Search a FASTA DNA record.")
    search_parser.add_argument("--fasta", default="data/sample_dna.fasta")
    search_parser.add_argument("--record", default=None)
    search_parser.add_argument("--pattern", required=True)
    search_parser.set_defaults(function=run_search)

    benchmark_parser = subparsers.add_parser(
        "benchmark",
        help="Run controlled timing and comparison experiments.",
    )
    benchmark_parser.add_argument("--output-dir", default="results")
    benchmark_parser.add_argument("--repeats", type=int, default=3)
    benchmark_parser.add_argument("--seed", type=int, default=42)
    benchmark_parser.set_defaults(function=run_benchmark_command)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.function(args)


if __name__ == "__main__":
    main()
