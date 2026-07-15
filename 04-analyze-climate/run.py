"""
04 — Climate Data Analysis

Analyzes temperature trends, rainfall patterns, and seasonal
variation across 8 major Australian cities.

Usage:
    python 04-analyze-climate/run.py
"""

import os
import sys

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

import pandas as pd
from data.generator import generate_climate_data
from data.processor import clean_climate_data, annual_climate_summary
from analysis.statistics import temperature_trend, climate_extremes


def main():
    print("=" * 55)
    print("  AusData Analytics — 04: Climate Analysis")
    print("=" * 55)

    raw = pd.DataFrame(generate_climate_data())
    clean = clean_climate_data(raw)
    annual = annual_climate_summary(clean)

    print("\n1. Temperature Trends (warming per year):")
    trends = temperature_trend(annual)
    for _, row in trends.sort_values("trend_c_per_year", ascending=False).iterrows():
        arrow = "↑" if row["trend_c_per_year"] > 0 else "↓"
        print(f"   {row['city']:<12s} {arrow} {row['trend_c_per_year']:.4f}°C/year")

    print("\n2. Temperature Ranges:")
    for city in raw["city"].unique():
        city_data = raw[raw["city"] == city]
        avg_max = city_data["max_temperature_c"].mean()
        avg_min = city_data["min_temperature_c"].mean()
        print(f"   {city:<12s} max {avg_max:.1f}°C  min {avg_min:.1f}°C  range {avg_max - avg_min:.1f}°C")

    print("\n3. Climate Extremes:")
    extremes = climate_extremes(raw)
    print("   Hottest:")
    for r in extremes["hottest"][:3]:
        print(f"     {r['city']:<10s} {r['max_temperature_c']:.1f}°C ({r['year']}-{r['month']:02d})")
    print("   Coldest:")
    for r in extremes["coldest"][:3]:
        print(f"     {r['city']:<10s} {r['min_temperature_c']:.1f}°C ({r['year']}-{r['month']:02d})")
    print("   Wettest:")
    for r in extremes["wettest"][:3]:
        print(f"     {r['city']:<10s} {r['rainfall_mm']:.0f}mm ({r['year']}-{r['month']:02d})")


if __name__ == "__main__":
    main()
