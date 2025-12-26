# Jupyter notebook overview

This short document explains how we use Jupyter notebooks in the tools-and-analysis repository.

## Purpose

Notebooks in this repository are used to:

- Explore the Kalshi API for research and prototyping.
- Produce plots and summary reports for internal analyses.
- Demonstrate how to work with datasets using the provided helper modules.

## Recommended environment setup

We recommend creating a Python virtual environment:

~~~bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install jupyterlab
~~~

Then start Jupyter Lab from the repository root:

~~~bash
jupyter lab
~~~

## Conventions

- Keep notebooks under the `notebooks/` directory.
- Name notebooks in a descriptive way (e.g. `market_depth_analysis.ipynb`).
- Where possible, factor repeated code into reusable Python modules under `utils/` or `scripts/` rather than embedding it in a notebook.

These conventions make it easier for collaborators to find, run, and review notebooks.
