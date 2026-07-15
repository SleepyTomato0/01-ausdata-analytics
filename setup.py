from setuptools import setup, find_packages

setup(
    name="ausdata-analytics",
    version="1.0.0",
    description="Australian public data analysis platform — education, climate, and demographics",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "matplotlib>=3.4.0",
        "seaborn>=0.11.0",
        "click>=8.0",
    ],
    entry_points={
        "console_scripts": [
            "ausdata=cli:main",
        ],
    },
    python_requires=">=3.9",
)
