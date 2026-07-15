"""Data cleaning and transformation utilities."""

import pandas as pd


def clean_university_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate university enrollment data."""
    df = df.copy()
    # Ensure numeric columns
    for col in ["year", "total_enrolled", "international_students", "domestic_students", "qs_world_rank"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    # Drop invalid rows
    df = df.dropna(subset=["year", "total_enrolled"])
    # Validate data ranges
    df = df[(df["year"] >= 2010) & (df["year"] <= 2024)]
    df = df[df["total_enrolled"] > 0]
    return df.reset_index(drop=True)


def clean_climate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate climate data."""
    df = df.copy()
    for col in ["year", "month", "avg_temperature_c", "rainfall_mm"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["year", "month", "avg_temperature_c"])
    df = df[(df["year"] >= 2000) & (df["year"] <= 2024)]
    df = df[(df["month"] >= 1) & (df["month"] <= 12)]
    return df.reset_index(drop=True)


def clean_population_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate population data."""
    df = df.copy()
    for col in ["year", "population", "total_population"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["year", "population"])
    df = df[(df["year"] >= 2000) & (df["year"] <= 2024)]
    df = df[df["population"] > 0]
    return df.reset_index(drop=True)


def pivot_university_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate university data to yearly totals per institution."""
    return (
        df.groupby(["university", "state", "group", "year"], as_index=False)
        .agg(
            total_enrolled=("total_enrolled", "sum"),
            international_students=("international_students", "sum"),
            domestic_students=("domestic_students", "sum"),
            qs_world_rank=("qs_world_rank", "first"),
        )
        .assign(international_pct=lambda x: round(x["international_students"] / x["total_enrolled"] * 100, 1))
    )


def annual_climate_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate climate data to yearly averages per city."""
    return (
        df.groupby(["city", "state", "year"], as_index=False)
        .agg(
            avg_temperature=("avg_temperature_c", "mean"),
            max_temperature=("max_temperature_c", "max"),
            min_temperature=("min_temperature_c", "min"),
            total_rainfall=("rainfall_mm", "sum"),
        )
        .round(1)
    )


def annual_population_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate population data to yearly totals per state."""
    return (
        df.groupby(["state", "year"], as_index=False)
        .agg(population=("total_population", "first"))
        .drop_duplicates()
        .reset_index(drop=True)
    )
