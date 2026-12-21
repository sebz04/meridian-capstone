"""Turn the saved USAFacts connector response into a CSV.

Method: USAFacts MCP connector, source `bls`, tool `getSeriesData`.
The connector returned the rows inline to the agent, which saved the
response unchanged as workshop-03/data/usafacts_unemployment_response.json.
This script reads that file; it does not call any API.

Output: workshop-03/data/usafacts_unemployment.csv, one row per month,
oldest first. Values are kept as BLS returned them (strings). It also
reports every month from January 2020 to December 2024 that is absent
or has the BLS "no value" marker "-".

Run from the repo root:
  .venv/bin/python workshop-03/pulls/usafacts_unemployment.py
"""

import csv
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "workshop-03" / "data" / "usafacts_unemployment_response.json"
OUT = REPO_ROOT / "workshop-03" / "data" / "usafacts_unemployment.csv"
YEARS = range(2020, 2025)


def main() -> None:
    resp = json.loads(SRC.read_text())
    if resp.get("status") != "REQUEST_SUCCEEDED":
        sys.exit(f"Response status was {resp.get('status')}. Nothing saved.")
    series = resp["Results"]["series"]
    if not series or not series[0].get("data"):
        sys.exit("The response holds no data rows. Nothing saved.")

    s = series[0]
    cat = s.get("catalog", {})
    rows = sorted(
        (r for r in s["data"] if r["period"].startswith("M") and r["period"] != "M13"),
        key=lambda r: (r["year"], r["period"]),
    )

    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["series_id", "area", "seasonality", "year", "month",
                     "month_name", "unemployment_rate"])
        for r in rows:
            w.writerow([s["seriesID"], cat.get("area", ""), cat.get("seasonality", ""),
                        r["year"], r["period"][1:], r["periodName"], r["value"]])

    have = {(int(r["year"]), int(r["period"][1:])): r["value"] for r in rows}
    missing = [f"{y}-{m:02d}" for y in YEARS for m in range(1, 13)
               if have.get((y, m), "-").strip() in ("", "-", ".")]

    print(f"Saved {len(rows)} rows to {OUT.relative_to(REPO_ROOT)}")
    print("Months with no value:", ", ".join(missing) if missing else "none")


if __name__ == "__main__":
    main()
