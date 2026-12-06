# Exact Pattern Matching Benchmark Suite

**Project 6 - Introduction to Bioinformatics**  
**Naive Exact Matching vs. Boyer-Moore**

This project searches for an exact DNA pattern inside a DNA sequence, then compares two algorithms:

1. **Naive search**: checks each possible alignment from left to right.
2. **Boyer-Moore**: compares from right to left and uses the **Bad Character** and **Good Suffix** rules to skip alignments safely.

The implementation is written in beginner-friendly Python and uses only the Python standard library. The chart files are generated as SVG files, so no charting package is required.

## 1. Requirements

- Python 3.10 or newer.
- No `pip install` step is required.
- Windows, Linux, and macOS are supported.

Check the installed Python version:

```bash
python --version
```

On some Linux/macOS systems, use `python3` instead of `python`.

## 2. Project files

```text
Exact_Pattern_Matching_Benchmark_Suite/
├── main.py
├── requirements.txt
├── run_project.bat
├── run_project.sh
├── src/
│   ├── __init__.py
│   ├── pattern_matching.py
│   ├── fasta_reader.py
│   ├── benchmark.py
│   └── charts.py
├── data/
│   └── sample_dna.fasta
├── tests/
│   ├── test_pattern_matching.py
│   └── test_fasta_reader.py
├── results/
│   ├── raw_timing.csv
│   ├── summary.csv
│   └── charts/
│       ├── query_time_by_text_length.svg
│       ├── comparisons_by_text_length.svg
│       └── preprocessing_query_breakdown.svg
└── docs/
    ├── COURSE_SECTION_MAPPING_AR.md
    ├── CODE_WALKTHROUGH_AR.md
    ├── TECHNICAL_REPORT_AR.md
    ├── TEAM_PLAN_AR.md
    └── ACTIVITY_LOG_TEMPLATE.md

```

## 3. Run one DNA search

Open a terminal in the project folder and run:

```bash
python main.py search --pattern ATGACG
```

The default input is `data/sample_dna.fasta`. The program searches the first record when `--record` is not supplied.

Choose a specific record:

```bash
python main.py search --fasta data/sample_dna.fasta --record demo_gene_2 --pattern GATGAC
```

The output includes:

- All zero-based match positions.
- All one-based start positions.
- Character comparisons for each algorithm.
- Boyer-Moore preprocessing time.
- Search time and total time.
- A correctness check against Python's `str.find` reference.

**Coordinates:** zero-based position `0` is the first DNA base. The corresponding one-based start position is `1`.

## 4. Run the unit tests

```bash
python -m unittest discover -s tests -v
```

The tests cover the hand-worked example from the course slides, overlapping matches, missing patterns, empty patterns, invalid FASTA input, and randomized cross-validation.

## 5. Run all benchmark experiments

```bash
python main.py benchmark --repeats 3 --seed 42
```

This command creates or updates:

- `results/raw_timing.csv`: one row for each algorithm run.
- `results/summary.csv`: averages grouped by experiment settings.
- `results/charts/*.svg`: simple analysis figures.

The default experiment varies:

| Factor | Values |
|---|---|
| DNA text length | 1,000; 5,000; 20,000 bases |
| Pattern length | 6; 12 bases |
| Base composition | Balanced; AT-rich; GC-rich |
| Requested match frequency | None; low (1 match); high (8 matches) |
| Repetitions | 3 |

This gives 54 experiment settings, 162 repeated datasets, and 324 algorithm measurements (two algorithms per dataset).

Use a different seed to generate a different reproducible set of DNA examples:

```bash
python main.py benchmark --repeats 5 --seed 2027
```

## 6. What the measurements mean

- **Character comparisons:** how many text-pattern character comparisons the search loop performs.
- **Preprocessing time:** time to build Boyer-Moore's bad-character and good-suffix tables. Naive search has no preprocessing stage, so its value is zero.
- **Query time:** time spent searching the text after preprocessing.
- **Total time:** preprocessing time plus query time.

Boyer-Moore preprocessing is included in `total_seconds`. This matters when the pattern is used for only one query. When the same pattern is searched in many texts, the preprocessing tables can be reused and the one-time cost can be amortized.

Python's `str.find` is used only as an independent correctness reference. It is not used to implement either search algorithm.

## 7. Dataset note

The project requires DNA strings over `{A, C, G, T}`. The supplied course files `seq.fasta` and `HAPPENN_dataset.fasta` contain protein/peptide sequences, not DNA sequences. They are therefore **not** treated as DNA benchmark input. This repository includes a clearly labelled synthetic DNA FASTA example and generates synthetic DNA benchmarks with documented base distributions.

The synthetic examples are educational test data. They are not clinical or biological claims about a real organism.

## 8. Limitations

- The FASTA reader deliberately accepts only A, C, G, and T. Ambiguous symbols such as `N` are rejected rather than silently removed.
- Search is exact: substitutions, insertions, and deletions are not treated as matches.
- Timing values depend on hardware, Python version, background load, and run-to-run noise. Use repeated measurements and compare trends, not a single tiny timing value.
- The algorithms search one selected FASTA record at a time; they do not align sequences or search both DNA strands automatically.

---

**Project success check:** both algorithms must return the same match coordinates, including overlaps, and every performance claim must be backed by repeatable measurements.
