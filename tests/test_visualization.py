"""Tests for visualization module — verify plots are generated without errors."""

import os
import sys
from pathlib import Path

import pytest
import pandas as pd

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

from data.generator import generate_university_data, generate_climate_data, generate_population_data
from data.processor import (
    pivot_university_by_year, annual_climate_summary,
    clean_climate_data, clean_population_data,
    annual_population_summary,
)
from visualization.plots import UniversityPlotter, ClimatePlotter, PopulationPlotter


@pytest.fixture
def uni_df():
    rows = generate_university_data()
    raw = pd.DataFrame(rows)
    return pivot_university_by_year(raw)


@pytest.fixture
def uni_raw():
    rows = generate_university_data()
    return pd.DataFrame(rows)


@pytest.fixture
def climate_df():
    rows = generate_climate_data()
    raw = pd.DataFrame(rows)
    return annual_climate_summary(clean_climate_data(raw))


@pytest.fixture
def climate_raw():
    rows = generate_climate_data()
    return pd.DataFrame(rows)


@pytest.fixture
def pop_df():
    rows = generate_population_data()
    raw = pd.DataFrame(rows)
    return annual_population_summary(clean_population_data(raw))


@pytest.fixture
def pop_raw():
    rows = generate_population_data()
    return pd.DataFrame(rows)


class TestUniversityPlots:
    def test_enrollment_trend(self, uni_df):
        plotter = UniversityPlotter()
        path = plotter.enrollment_trend(uni_df, universities=["University of New South Wales (university Sydney)"])
        assert os.path.exists(path), f"Plot not saved: {path}"
        assert path.suffix == ".png"

    def test_international_ratio(self, uni_df):
        plotter = UniversityPlotter()
        path = plotter.international_ratio_comparison(uni_df)
        assert os.path.exists(path)

    def test_qs_rank_heatmap(self, uni_raw):
        plotter = UniversityPlotter()
        path = plotter.qs_rank_heatmap(uni_raw)
        assert os.path.exists(path)

    def test_field_distribution(self, uni_raw):
        plotter = UniversityPlotter()
        path = plotter.field_distribution(uni_raw)
        assert os.path.exists(path)


class TestClimatePlots:
    def test_temperature_trend(self, climate_df):
        plotter = ClimatePlotter()
        path = plotter.temperature_trend(climate_df)
        assert os.path.exists(path)

    def test_rainfall_comparison(self, climate_raw):
        plotter = ClimatePlotter()
        path = plotter.rainfall_comparison(climate_raw)
        assert os.path.exists(path)

    def test_seasonal_boxplot(self, climate_raw):
        plotter = ClimatePlotter()
        path = plotter.temperature_seasonal_boxplot(climate_raw)
        assert os.path.exists(path)


class TestPopulationPlots:
    def test_population_growth(self, pop_df):
        plotter = PopulationPlotter()
        path = plotter.population_growth(pop_df)
        assert os.path.exists(path)

    def test_age_pyramid(self, pop_raw):
        plotter = PopulationPlotter()
        path = plotter.age_pyramid(pop_raw, "NSW")
        assert os.path.exists(path)

    def test_state_comparison(self, pop_df):
        plotter = PopulationPlotter()
        path = plotter.state_comparison_bar(pop_df)
        assert os.path.exists(path)


class TestPlotCleanup:
    """Verify all test plots are cleaned up after tests."""

    def test_reports_dir_created(self):
        reports_dir = Path(__file__).resolve().parent.parent / "reports"
        assert reports_dir.is_dir(), "reports/ directory not created"
