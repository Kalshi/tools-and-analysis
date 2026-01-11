# Reproducibility Guidelines

This document describes best practices for making analysis results
reproducible when working with Kalshi tools and datasets.

## Environment consistency

- Use a virtual environment for Python projects.
- Pin dependency versions in `requirements.txt` or a lockfile.
- Record the Python version used to run the analysis.

## Data provenance

- Document the source of all datasets (API endpoint, snapshot date).
- Avoid modifying raw data in-place.
- Store intermediate processed data separately from raw inputs.

## Randomness control

- Set random seeds for libraries such as `random`, `numpy`, or `torch`.
- Document seed values in analysis scripts or notebooks.

## Execution notes

- Log command-line arguments and configuration values.
- Capture timestamps for data extraction and analysis runs.
- Keep scripts idempotent where possible.

Following these practices helps ensure results can be verified
and reproduced by other contributors.
