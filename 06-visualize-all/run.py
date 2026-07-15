"""
06 — Visualization Generator

Generates all publication-quality plots for the three datasets
and saves them to reports/. Requires datasets to have been
generated first (run 01-generate-datasets/run.py).

Outputs 10 plots in reports/:
  - enrollment_trend.png, international_ratio.png
  - qs_rank_heatmap.png, field_distribution.png
  - temperature_trend.png, rainfall_patterns.png
  - seasonal_temperature_boxplot.png
  - population_growth.png, age_pyramid_nsw.png
  - state_population_comparison.png

Usage:
    python 06-visualize-all/run.py
"""

import os
import sys

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

from data.loader import load_dataset
from data.processor import (
    pivot_university_by_year, annual_climate_summary,
    annual_population_summary,
)
from visualization.plots import UniversityPlotter, ClimatePlotter, PopulationPlotter


def main():
    print("=" * 55)
    print("  AusData Analytics — 06: Visualization Generator")
    print("=" * 55)

    print("\n[1/3] University plots...")
    uni = load_dataset("australian_universities")
    uni_pivot = pivot_university_by_year(uni)
    up = UniversityPlotter()
    up.enrollment_trend(uni_pivot)
    up.international_ratio_comparison(uni_pivot)
    up.qs_rank_heatmap(uni)
    up.field_distribution(uni)

    print("[2/3] Climate plots...")
    climate = load_dataset("australian_climate")
    climate_annual = annual_climate_summary(climate)
    cp = ClimatePlotter()
    cp.temperature_trend(climate_annual)
    cp.rainfall_comparison(climate)
    cp.temperature_seasonal_boxplot(climate)

    print("[3/3] Population plots...")
    pop = load_dataset("australian_population")
    pop_annual = annual_population_summary(pop)
    pp = PopulationPlotter()
    pp.population_growth(pop_annual)
    pp.age_pyramid(pop, "NSW")
    pp.state_comparison_bar(pop_annual)

    print("\nAll 10 plots saved to reports/")


if __name__ == "__main__":
    main()
