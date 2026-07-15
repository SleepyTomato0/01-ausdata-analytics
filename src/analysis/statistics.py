"""
Statistical analysis module for Australian datasets.

Provides descriptive statistics, growth calculations,
and comparative analysis across dimensions.
"""

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# University statistics
# ---------------------------------------------------------------------------


def university_growth_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate year-over-year enrollment growth for each university."""
    df = df.copy().sort_values(["university", "year"])
    df["growth_pct"] = df.groupby("university")["total_enrolled"].pct_change() * 100
    return df


def top_universities_by_international_ratio(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top N universities by international student percentage in the latest year."""
    latest_year = df["year"].max()
    latest = df[df["year"] == latest_year].copy()
    return (
        latest.sort_values("international_pct", ascending=False)
        .head(n)[["university", "state", "total_enrolled", "international_pct", "qs_world_rank"]]
        .reset_index(drop=True)
    )


def field_of_study_comparison(df: pd.DataFrame, universities: list[str] = None) -> pd.DataFrame:
    """Compare field-of-study distribution across selected universities."""
    if universities:
        df = df[df["university"].isin(universities)]
    return (
        df.groupby(["university", "field_of_study"], as_index=False)["total_enrolled"]
        .sum()
        .assign(pct=lambda x: x.groupby("university")["total_enrolled"].transform(lambda v: v / v.sum() * 100))
        .round(1)
    )


def qs_rank_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Year-over-year QS rank changes per university (lower is better)."""
    return (
        df[["university", "year", "qs_world_rank"]]
        .drop_duplicates()
        .sort_values(["university", "year"])
        .assign(rank_change=lambda x: x.groupby("university")["qs_world_rank"].diff() * -1)
        .dropna()
    )


# ---------------------------------------------------------------------------
# Climate statistics
# ---------------------------------------------------------------------------


def temperature_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate linear temperature trend for each city."""
    results = []
    for city, group in df.groupby("city"):
        years = group["year"].values
        temps = group["avg_temperature"].values
        if len(years) >= 2:
            slope, intercept = np.polyfit(years, temps, 1)
            results.append({"city": city, "trend_c_per_year": round(slope, 4), "base_temp": round(intercept, 2)})
    return pd.DataFrame(results)


def climate_extremes(df: pd.DataFrame, top_n: int = 5) -> dict:
    """Find extreme weather records from raw monthly data."""
    return {
        "hottest": df.nlargest(top_n, "max_temperature_c")[["city", "year", "month", "max_temperature_c"]].to_dict("records"),
        "coldest": df.nsmallest(top_n, "min_temperature_c")[["city", "year", "month", "min_temperature_c"]].to_dict("records"),
        "wettest": df.nlargest(top_n, "rainfall_mm")[["city", "year", "month", "rainfall_mm"]].to_dict("records"),
    }


# ---------------------------------------------------------------------------
# Population statistics
# ---------------------------------------------------------------------------


def population_growth(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate year-over-year population growth by state."""
    df = df.copy().sort_values(["state", "year"])
    df["growth_pct"] = df.groupby("state")["population"].pct_change() * 100
    return df


def state_comparison(df: pd.DataFrame, year: int = None) -> pd.DataFrame:
    """Compare population across states for a given year (default: latest)."""
    if year is None:
        year = df["year"].max()
    return (
        df[df["year"] == year][["state", "population"]]
        .drop_duplicates()
        .sort_values("population", ascending=False)
        .reset_index(drop=True)
    )


def age_distribution(df: pd.DataFrame, state: str = None, year: int = None) -> pd.DataFrame:
    """Get age distribution for a state and year."""
    if year is None:
        year = df["year"].max()
    subset = df[df["year"] == year].copy()
    if state:
        subset = subset[subset["state"] == state]
    total = subset.groupby("age_group")["population"].sum().reset_index()
    total["pct"] = (total["population"] / total["population"].sum() * 100).round(1)
    return total.sort_values("age_group").reset_index(drop=True)
