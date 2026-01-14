import csv
import sys

"""
Simple sanity check for market volume data.

The script scans a CSV file with market volumes and reports:
- markets with zero volume
- markets with negative volume values
"""

if len(sys.argv) < 2:
    print("Usage: python check_market_volume.py <path_to_csv>")
    sys.exit(1)

csv_path = sys.argv[1]

zero_volume = []
negative_volume = []

with open(csv_path, newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        market_id = row.get("market_id")
        volume = float(row.get("volume", 0))

        if volume == 0:
            zero_volume.append(market_id)
        elif volume < 0:
            negative_volume.append(market_id)

print("Market volume sanity check results:")
print(f"Markets with zero volume: {len(zero_volume)}")
print(f"Markets with negative volume: {len(negative_volume)}")

if zero_volume:
    print("Zero volume markets:")
    for m in zero_volume:
        print("-", m)

if negative_volume:
    print("Negative volume markets:")
    for m in negative_volume:
        print("-", m)
