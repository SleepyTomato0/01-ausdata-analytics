"""
AusData Analytics — CLI entry point.

Usage:
    python -m src.cli generate    # Generate all datasets
    python -m src.cli analyze     # Run full analysis and generate all plots
    python -m src.cli all         # Generate data + analyze + show summary
    python -m src.cli summary     # Print a quick text summary of key findings
"""

import sys
import os

_SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

import pandas as pd
from data.generator import generate_all
from data.loader import load_dataset
from data.processor import (
    clean_university_data,
    clean_climate_data,
    clean_population_data,
    pivot_university_by_year,
    annual_climate_summary,
    annual_population_summary,
)
from analysis.statistics import (
    top_universities_by_international_ratio,
    temperature_trend,
    state_comparison,
    age_distribution,
)
from visualization.plots import (
    UniversityPlotter,
    ClimatePlotter,
    PopulationPlotter,
)


def _generate():
    print("=" * 60)
    print("  AusData Analytics -- Generating Datasets")
    print("=" * 60)
    generate_all(force=True)


def _analyze():
    print("=" * 60)
    print("  AusData Analytics -- Running Full Analysis")
    print("=" * 60)

    print("\n[1/6] Loading and cleaning university data...")
    uni_raw = load_dataset("australian_universities")
    uni_clean = clean_university_data(uni_raw)
    uni_pivot = pivot_university_by_year(uni_clean)

    print("[2/6] Generating university visualizations...")
    up = UniversityPlotter()
    up.enrollment_trend(uni_pivot)
    up.international_ratio_comparison(uni_pivot)
    up.qs_rank_heatmap(uni_clean)
    up.field_distribution(uni_clean)

    top = top_universities_by_international_ratio(uni_pivot)
    print("\n  Top universities by international student ratio:")
    for _, row in top.iterrows():
        print(f"    {row['university']:<50s} {row['international_pct']:5.1f}%  (QS rank: {row['qs_world_rank']})")

    print("\n[3/6] Loading and cleaning climate data...")
    climate_raw = load_dataset("australian_climate")
    climate_clean = clean_climate_data(climate_raw)
    climate_annual = annual_climate_summary(climate_clean)

    print("[4/6] Generating climate visualizations...")
    cp = ClimatePlotter()
    cp.temperature_trend(climate_annual)
    cp.rainfall_comparison(climate_clean)
    cp.temperature_seasonal_boxplot(climate_clean)

    trends = temperature_trend(climate_annual)
    print("\n  Temperature trends (warming per year):")
    for _, row in trends.iterrows():
        arrow = "+" if row["trend_c_per_year"] > 0 else ""
        print(f"    {row['city']:<12s} {arrow} {row['trend_c_per_year']:.4f}C/year")

    print("\n[5/6] Loading and cleaning population data...")
    pop_raw = load_dataset("australian_population")
    pop_clean = clean_population_data(pop_raw)
    pop_annual = annual_population_summary(pop_clean)

    print("[6/6] Generating population visualizations...")
    pp = PopulationPlotter()
    pp.population_growth(pop_annual)
    pp.age_pyramid(pop_clean, "NSW")
    pp.state_comparison_bar(pop_annual)

    comparison = state_comparison(pop_annual)
    print("\n  Population by state (latest year):")
    for _, row in comparison.iterrows():
        print(f"    {row['state']:<5s} {row['population'] / 1_000_000:,.2f}M")

    print("\n" + "=" * 60)
    print("  Analysis complete! All plots saved to reports/")
    print("=" * 60)


def _summary():
    """Print a concise text summary of key findings."""
    print()
    print("  A U S T R A L I A N   D A T A   S U M M A R Y")
    print("  =============================================")

    # --- University ---
    uni_raw = load_dataset("australian_universities")
    uni_clean = clean_university_data(uni_raw)
    uni_pivot = pivot_university_by_year(uni_clean)

    latest_year = uni_pivot["year"].max()
    print(f"\n  [Education] (data as of {latest_year})")
    print(f"  {'-' * 50}")

    top = top_universities_by_international_ratio(uni_pivot, n=5)
    for i, (_, row) in enumerate(top.iterrows(), 1):
        print(f"    {i}. {row['university'][:45]:45s} Intl: {row['international_pct']:5.1f}%  QS: {row['qs_world_rank']}")

    # --- Climate ---
    climate_raw = load_dataset("australian_climate")
    climate_clean = clean_climate_data(climate_raw)
    climate_annual = annual_climate_summary(climate_clean)

    print(f"\n  [Climate] (2000–{climate_annual['year'].max()})")
    print(f"  {'-' * 50}")
    trends = temperature_trend(climate_annual)
    hottest = trends.loc[trends["trend_c_per_year"].idxmax()]
    print(f"    Fastest warming: {hottest['city']} ({hottest['trend_c_per_year']:.4f}C/year)")
    city_means = climate_annual.groupby("city")["avg_temperature"].mean()
    warmest = city_means.idxmax()
    print(f"    Warmest city:    {warmest} (avg {city_means.max():.1f}C)")

    # --- Population ---
    pop_raw = load_dataset("australian_population")
    pop_clean = clean_population_data(pop_raw)
    pop_annual = annual_population_summary(pop_clean)

    print(f"\n  [Population] (2000–{pop_annual['year'].max()})")
    print(f"  {'-' * 50}")
    comparison = state_comparison(pop_annual)
    total_pop = comparison["population"].sum()
    print(f"    Total Australia: {total_pop / 1_000_000:,.2f}M")
    largest = comparison.iloc[0]
    print(f"    Largest state:   {largest['state']} ({largest['population'] / 1_000_000:,.2f}M)")
    print()


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m src.cli [generate|analyze|summary|all]")
        sys.exit(1)

    command = sys.argv[1]

    if command == "generate":
        _generate()
    elif command == "analyze":
        _analyze()
    elif command == "summary":
        _summary()
    elif command == "all":
        _generate()
        print()
        _analyze()
        print()
        _summary()
    else:
        print(f"Unknown command: {command}")
        print("Usage: python -m src.cli [generate|analyze|summary|all]")
        sys.exit(1)


if __name__ == "__main__":
    main()
