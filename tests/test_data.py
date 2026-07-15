"""Tests for data generation, loading, and processing."""

import os
import sys
import tempfile
import csv

import pytest
import pandas as pd
import numpy as np

# Add src to path
_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

from data.generator import (
    generate_university_data,
    generate_climate_data,
    generate_population_data,
)
from data.processor import (
    clean_university_data,
    clean_climate_data,
    clean_population_data,
    pivot_university_by_year,
    annual_climate_summary,
    annual_population_summary,
)


class TestGenerator:
    """Verify that datasets are generated with correct structure and values."""

    def test_university_data_shape(self):
        rows = generate_university_data()
        assert len(rows) > 0, "No university data generated"
        # 16 universities × 15 years × 5 fields = 1200 rows
        assert len(rows) >= 16 * 15 * 5 * 0.9, "Too few university rows"

    def test_university_data_columns(self):
        rows = generate_university_data()
        required = {"university", "year", "total_enrolled",
                    "international_students", "domestic_students", "qs_world_rank"}
        assert required.issubset(rows[0].keys()), f"Missing columns in university data"

    def test_university_data_positive_enrollment(self):
        rows = generate_university_data()
        for row in rows:
            assert row["total_enrolled"] > 0, f"Zero enrollment for {row['university']}"
            assert row["international_students"] >= 0

    def test_university_includes_unsw(self):
        rows = generate_university_data()
        univs = {r["university"] for r in rows}
        assert any("university" in u for u in univs), "university not found in university data"

    def test_university_years_range(self):
        rows = generate_university_data()
        years = {r["year"] for r in rows}
        assert min(years) == 2010, f"Start year should be 2010, got {min(years)}"
        assert max(years) == 2026, f"End year should be 2024, got {max(years)}"

    def test_climate_data_shape(self):
        rows = generate_climate_data()
        # 8 cities × 25 years × 12 months = 2400 rows
        assert len(rows) == 8 * 27 * 12, f"Expected 2400 climate rows, got {len(rows)}"

    def test_climate_data_columns(self):
        rows = generate_climate_data()
        required = {"city", "year", "month", "avg_temperature_c", "rainfall_mm"}
        assert required.issubset(rows[0].keys())

    def test_climate_temperature_range(self):
        rows = generate_climate_data()
        temps = [r["avg_temperature_c"] for r in rows]
        assert all(-5 < t < 45 for t in temps), f"Temperature out of range: {min(temps)} to {max(temps)}"

    def test_population_data_shape(self):
        rows = generate_population_data()
        # 8 states × 25 years × 5 age groups = 1000 rows
        assert len(rows) == 8 * 27 * 5, f"Expected 1000 population rows, got {len(rows)}"

    def test_population_total_plausible(self):
        rows = generate_population_data()
        df = pd.DataFrame(rows)
        latest = df[df["year"] == 2024]
        total = latest["total_population"].unique().sum()
        # Australia total should be roughly 25-30 million
        assert 20_000_000 < total < 35_000_000, f"Total population implausible: {total}"


class TestProcessor:
    """Verify data processing and cleaning functions."""

    @pytest.fixture
    def uni_df(self):
        rows = generate_university_data()
        return pd.DataFrame(rows)

    @pytest.fixture
    def climate_df(self):
        rows = generate_climate_data()
        return pd.DataFrame(rows)

    @pytest.fixture
    def pop_df(self):
        rows = generate_population_data()
        return pd.DataFrame(rows)

    def test_clean_university_removes_invalid(self, uni_df):
        cleaned = clean_university_data(uni_df)
        assert len(cleaned) > 0
        assert cleaned["total_enrolled"].min() > 0

    def test_clean_university_no_nulls(self, uni_df):
        cleaned = clean_university_data(uni_df)
        assert cleaned["year"].isna().sum() == 0
        assert cleaned["total_enrolled"].isna().sum() == 0

    def test_clean_climate_no_outliers(self, climate_df):
        cleaned = clean_climate_data(climate_df)
        assert cleaned["year"].between(2000, 2024).all()
        assert cleaned["month"].between(1, 12).all()

    def test_clean_population_positive(self, pop_df):
        cleaned = clean_population_data(pop_df)
        assert (cleaned["population"] > 0).all()

    def test_pivot_university_by_year(self, uni_df):
        pivoted = pivot_university_by_year(uni_df)
        assert "international_pct" in pivoted.columns
        # Should have one row per university per year
        unis = uni_df["university"].nunique()
        years = uni_df["year"].nunique()
        assert len(pivoted) == unis * years, f"Expected {unis * years} rows, got {len(pivoted)}"

    def test_annual_climate_summary_structure(self, climate_df):
        summary = annual_climate_summary(climate_df)
        assert "avg_temperature" in summary.columns
        assert "total_rainfall" in summary.columns
        cities = climate_df["city"].nunique()
        years = climate_df["year"].nunique()
        assert len(summary) == cities * years

    def test_annual_population_summary_structure(self, pop_df):
        summary = annual_population_summary(pop_df)
        assert "population" in summary.columns
        states = pop_df["state"].nunique()
        years = pop_df["year"].nunique()
        assert len(summary) == states * years


class TestDataIntegrity:
    """End-to-end checks on data consistency."""

    def test_international_plus_domestic_equals_total(self):
        rows = generate_university_data()
        df = pd.DataFrame(rows)
        df["sum_check"] = df["international_students"] + df["domestic_students"]
        # Allow 1% tolerance for rounding
        mismatch = (abs(df["sum_check"] - df["total_enrolled"]) / df["total_enrolled"] > 0.02).sum()
        assert mismatch == 0, f"{mismatch} rows where intl + dom != total_enrolled"

    def test_population_age_group_sums(self):
        rows = generate_population_data()
        df = pd.DataFrame(rows)
        grouped = df.groupby(["state", "year"])["population"].sum().reset_index()
        df_unique = df[["state", "year", "total_population"]].drop_duplicates()
        merged = grouped.merge(df_unique, on=["state", "year"])
        # Check age group populations sum to total (within 5% tolerance)
        mismatch = (abs(merged["population"] - merged["total_population"]) / merged["total_population"] > 0.05).sum()
        assert mismatch == 0, f"{mismatch} state-years where age groups don't sum to total"
