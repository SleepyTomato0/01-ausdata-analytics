"""Data loading utilities."""

import os
import pandas as pd

_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw")


def list_available_datasets():
    """Return a list of available CSV datasets in the raw data directory."""
    if not os.path.isdir(_DATA_DIR):
        return []
    return sorted(
        f for f in os.listdir(_DATA_DIR) if f.endswith(".csv")
    )


def load_dataset(name: str) -> pd.DataFrame:
    """
    Load a raw dataset by filename (with or without .csv).

    Parameters
    ----------
    name : str
        Dataset name, e.g. "australian_universities" or "australian_universities.csv"

    Returns
    -------
    pd.DataFrame
    """
    if not name.endswith(".csv"):
        name += ".csv"
    path = os.path.join(_DATA_DIR, name)
    if not os.path.exists(path):
        available = list_available_datasets()
        raise FileNotFoundError(
            f"Dataset '{name}' not found. "
            f"Available datasets: {available}"
        )
    return pd.read_csv(path)
