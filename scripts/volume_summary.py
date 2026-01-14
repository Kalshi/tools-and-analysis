import csv

total_volume = {}

with open("data/markets.csv", newline="") as infile:
    reader = csv.DictReader(infile)
    for row in reader:
        market = row["market_id"]
        volume = float(row["volume"])
        total_volume[market] = total_volume.get(market, 0) + volume

with open("volume_summary.csv", "w", newline="") as outfile:
    writer = csv.writer(outfile)
    writer.writerow(["market_id", "total_volume"])
    for market, vol in total_volume.items():
        writer.writerow([market, vol])
print("Summary saved to volume_summary.csv")
