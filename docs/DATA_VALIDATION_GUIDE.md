# Data Validation and Sanity Checks Guide

This document outlines basic data validation and sanity checks
recommended when working with Kalshi datasets and analysis scripts.

## Input data checks

- Verify input files exist and are not empty.
- Validate schema and column names before processing.
- Ensure timestamps are in the expected timezone and format.
- Check for duplicated or missing rows.

## Numerical sanity checks

- Validate value ranges (e.g. probabilities between 0 and 1).
- Detect outliers that may indicate data ingestion issues.
- Confirm aggregation results match raw data totals.

## Consistency checks

- Ensure related datasets cover the same time ranges.
- Cross-check identifiers across different sources.
- Verify joins do not unexpectedly drop rows.

## Reproducibility

- Log the data source and extraction timestamp.
- Pin library versions used for analysis.
- Store intermediate artifacts when results are reused.

Applying these checks early helps prevent subtle analysis errors
and improves confidence in downstream results.
