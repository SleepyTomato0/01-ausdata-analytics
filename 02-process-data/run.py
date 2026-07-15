"""
02 — Data Processing

Loads raw CSV datasets, cleans and validates them,
then shows data quality summaries.

Usage:
    python 02-process-data/run.py
"""

import os
import sys

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

import pandas as pd
from data.loader import load_dataset, list_available_datasets
from data.processor import (
    clean_university_data,
    clean_climate_data,
    clean_population_data,
    pivot_university_by_year,
    annual_climate_summary,
    annual_population_summary,
)


def main():
    print("=" * 55)
    print("  AusData Analytics — 02: Data Processing")
    print("=" * 55)

    datasets = list_available_datasets()
    print(f"\nAvailable datasets: {datasets}")

    print("\n--- University Data ---")
    uni = load_dataset("australian_universities")
    uni_clean = clean_university_data(uni)
    print(f"  Raw: {len(uni)} rows -> Clean: {len(uni_clean)} rows")
    print(f"  Years: {int(uni_clean['year'].min())}–{int(uni_clean['year'].max())}")
    print(f"  Universities: {uni_clean['university'].nunique()}")

    print("\n--- Climate Data ---")
    climate = load_dataset("australian_climate")
    climate_clean = clean_climate_data(climate)
    print(f"  Raw: {len(climate)} rows -> Clean: {len(climate_clean)} rows")
    print(f"  Years: {int(climate_clean['year'].min())}–{int(climate_clean['year'].max())}")
    print(f"  Cities: {climate_clean['city'].nunique()}")

    print("\n--- Population Data ---")
    pop = load_dataset("australian_population")
    pop_clean = clean_population_data(pop)
    print(f"  Raw: {len(pop)} rows -> Clean: {len(pop_clean)} rows")
    print(f"  Years: {int(pop_clean['year'].min())}–{int(pop_clean['year'].max())}")
    print(f"  States: {pop_clean['state'].nunique()}")

    print("\nData quality check complete — all datasets are clean and ready for analysis.")


if __name__ == "__main__":
    main()
