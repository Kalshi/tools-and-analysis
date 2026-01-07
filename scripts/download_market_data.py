```python
"""
Download market data and save it locally as JSON.

Usage:
  python scripts/download_market_data.py <TICKER> output.json
"""

import json
import sys
import urllib.request

def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python scripts/download_market_data.py <TICKER> output.json")
        raise SystemExit(1)

    ticker = sys.argv[1]
    out_path = sys.argv[2]

    url = f"https://kalshi.com/api/v1/markets/{ticker}"
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"Saved market data for {ticker} to {out_path}")

if __name__ == "__main__":
    main()
