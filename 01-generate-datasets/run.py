"""
01 — Dataset Generator

Generates three realistic Australian datasets and saves them to data/raw/
as CSV files. Run this first before any other module.

Usage:
    python 01-generate-datasets/run.py
"""

import os
import sys

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

from data.generator import generate_all

def main():
    print("=" * 55)
    print("  AusData Analytics — 01: Dataset Generator")
    print("=" * 55)
    generate_all(force=True)
    print("\nDatasets saved to data/raw/. You can now run any of:")
    print("  python 02-process-data/run.py")
    print("  python 03-analyze-universities/run.py")
    print("  python 04-analyze-climate/run.py")
    print("  python 05-analyze-population/run.py")
    print("  python 06-visualize-all/run.py")


if __name__ == "__main__":
    main()
