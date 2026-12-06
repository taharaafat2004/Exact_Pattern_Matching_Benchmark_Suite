@echo off
cd /d "%~dp0"
python --version
python main.py search --pattern ATGACG
python -m unittest discover -s tests -v
python main.py benchmark --repeats 3
pause
