"""Data loading and processing package."""
from . import generator
from .loader import load_dataset, list_available_datasets
from .processor import clean_university_data, clean_climate_data, clean_population_data

__all__ = [
    "generator",
    "load_dataset",
    "list_available_datasets",
    "clean_university_data",
    "clean_climate_data",
    "clean_population_data",
]
