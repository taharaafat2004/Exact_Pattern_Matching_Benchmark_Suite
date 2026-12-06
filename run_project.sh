#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 --version
python3 main.py search --pattern ATGACG
python3 -m unittest discover -s tests -v
python3 main.py benchmark --repeats 3
