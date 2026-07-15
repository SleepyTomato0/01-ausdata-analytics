"""Tests for statistical analysis functions."""

import os
import sys

import pytest
import pandas as pd
import numpy as np

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

from data.generator import generate_university_data, generate_climate_data, generate_population_data
from data.processor import (
    pivot_university_by_year, annual_climate_summary,
    clean_climate_data, annual_population_summary, clean_population_data
)
from analysis.statistics import (
    university_growth_rates,
    top_universities_by_international_ratio,
    field_of_study_comparison,
    qs_rank_trend,
    temperature_trend,
    climate_extremes,
    population_growth,
    state_comparison,
    age_distribution,
)


class TestUniversityStats:
    @pytest.fixture
    def df_pivot(self):
        """Aggregated yearly data (one row per university per year)."""
        rows = generate_university_data()
        raw = pd.DataFrame(rows)
        return pivot_university_by_year(raw)

    @pytest.fixture
    def df_raw(self):
        """Raw data with field_of_study breakdown (5 rows per university per year)."""
        rows = generate_university_data()
        return pd.DataFrame(rows)

    def test_growth_rates_calculated(self, df_pivot):
        result = university_growth_rates(df_pivot)
        assert "growth_pct" in result.columns

    def test_growth_rates_reasonable(self, df_pivot):
        result = university_growth_rates(df_pivot)
        valid = result["growth_pct"].dropna()
        assert (valid > -30).all() and (valid < 30).all()

    def test_top_international_ratio_size(self, df_pivot):
        top = top_universities_by_international_ratio(df_pivot, n=5)
        assert len(top) == 5
        assert "international_pct" in top.columns

    def test_top_international_sorted(self, df_pivot):
        top = top_universities_by_international_ratio(df_pivot)
        ratios = top["international_pct"].values
        assert all(ratios[i] >= ratios[i+1] for i in range(len(ratios)-1))

    def test_field_comparison_returns_percentages(self, df_raw):
        result = field_of_study_comparison(df_raw)
        assert "pct" in result.columns
        assert (result["pct"] > 0).all()

    def test_qs_rank_trend_structure(self, df_raw):
        trend = qs_rank_trend(df_raw)
        assert "rank_change" in trend.columns
        assert len(trend) > 0


class TestClimateStats:
    @pytest.fixture
    def df_annual(self):
        """Yearly climate summary (one row per city per year)."""
        rows = generate_climate_data()
        raw = pd.DataFrame(rows)
        return annual_climate_summary(clean_climate_data(raw))

    @pytest.fixture
    def df_raw(self):
        """Raw monthly climate data."""
        rows = generate_climate_data()
        return pd.DataFrame(rows)

    def test_temperature_trend_detected(self, df_annual):
        trends = temperature_trend(df_annual)
        assert len(trends) > 0
        assert "trend_c_per_year" in trends.columns

    def test_temperature_warming_trend(self, df_annual):
        trends = temperature_trend(df_annual)
        positive = (trends["trend_c_per_year"] > 0).sum()
        assert positive >= len(trends) * 0.5

    def test_climate_extremes_structure(self, df_raw):
        """Extremes should use raw monthly data (has month column, _c suffixes)."""
        extremes = climate_extremes(df_raw)
        assert "hottest" in extremes
        assert "coldest" in extremes
        assert "wettest" in extremes
        assert len(extremes["hottest"]) == 5
        assert len(extremes["coldest"]) == 5
        assert len(extremes["wettest"]) == 5


class TestPopulationStats:
    @pytest.fixture
    def df_annual(self):
        """Yearly population by state."""
        rows = generate_population_data()
        raw = pd.DataFrame(rows)
        return annual_population_summary(clean_population_data(raw))

    @pytest.fixture
    def df_raw(self):
        """Raw population data with age_group breakdown."""
        rows = generate_population_data()
        return pd.DataFrame(rows)

    def test_population_growth_calculated(self, df_annual):
        result = population_growth(df_annual)
        assert "growth_pct" in result.columns

    def test_state_comparison_shape(self, df_annual):
        result = state_comparison(df_annual)
        assert len(result) >= 6
        assert "population" in result.columns

    def test_state_comparison_sorted(self, df_annual):
        result = state_comparison(df_annual)
        pops = result["population"].values
        assert all(pops[i] >= pops[i+1] for i in range(len(pops)-1))

    def test_age_distribution_sums_to_100(self, df_raw):
        """Age distribution needs raw data (has age_group column)."""
        dist = age_distribution(df_raw, state="NSW")
        total_pct = dist["pct"].sum()
        assert 99.0 <= total_pct <= 101.0
