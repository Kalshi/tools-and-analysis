```python
"""
Generate a summary of basic data quality metrics for a CSV file.

Usage:
  python scripts/data_quality_report.py data.csv
"""

import sys
import pandas as pd

def main(path: str) -> None:
    df = pd.read_csv(path)
    report = {
        "row_count": len(df),
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum())
    }
  print(report)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/data_quality_report.py <csv_file>")
        sys.exit(1)
    main(sys.argv[1])
