"""Pull total population and median household income for every
California county from the most recent ACS 5-year dataset.

Method: Census Data API (https://api.census.gov), called directly.
Key: read from CENSUS_API_KEY in the repo-root .env. Never printed.
Output: workshop-03/data/census_counties.csv

Variables:
  B01003_001E  Total population
  B19013_001E  Median household income in the past 12 months
               (in inflation-adjusted dollars of the final year)

Values are written exactly as the API returns them. The ACS uses large
negative codes (e.g. -666666666) to mark estimates it could not make;
those are kept as-is, not replaced or filled.

Run from the repo root:
  .venv/bin/python workshop-03/pulls/census_counties.py
"""

import csv
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = REPO_ROOT / "workshop-03" / "data" / "census_counties.csv"

CATALOG_URL = "https://api.census.gov/data.json"
STATE_FIPS = "06"  # California
VARIABLES = {
    "B01003_001E": "total_population",
    "B19013_001E": "median_household_income",
}


def redact(text: str, key: str) -> str:
    return text.replace(key, "KEY") if key else text


def latest_acs5_vintage() -> int:
    """Find the newest vintage of the base ACS 5-year dataset (acs/acs5)
    listed in the Census API's own dataset catalog."""
    resp = requests.get(CATALOG_URL, timeout=60)
    resp.raise_for_status()
    vintages = [
        ds["c_vintage"]
        for ds in resp.json()["dataset"]
        if ds.get("c_dataset") == ["acs", "acs5"] and "c_vintage" in ds
    ]
    if not vintages:
        sys.exit("No acs/acs5 dataset found in the Census API catalog.")
    return max(vintages)


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    key = os.environ.get("CENSUS_API_KEY", "").strip()
    if not key:
        sys.exit("CENSUS_API_KEY is not set in .env. Stopping.")

    year = latest_acs5_vintage()
    base = f"https://api.census.gov/data/{year}/acs/acs5"
    get = ",".join(["NAME", *VARIABLES])
    query = f"get={get}&for=county:*&in=state:{STATE_FIPS}"

    # Shown in plain characters with the key replaced by KEY.
    print("Request:", f"{base}?{query}&key=KEY")

    resp = requests.get(f"{base}?{query}&key={key}", timeout=60)
    if resp.status_code != 200:
        sys.exit(
            f"Request failed: HTTP {resp.status_code}\n"
            + redact(resp.text[:500], key)
        )
    try:
        rows = resp.json()
    except ValueError:
        sys.exit("Response was not JSON:\n" + redact(resp.text[:500], key))

    if len(rows) < 2:
        sys.exit("The API returned no data rows. Nothing saved.")

    header, data = rows[0], rows[1:]
    idx = {name: header.index(name) for name in header}

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["year", "dataset", "county_name", "state_fips", "county_fips",
             *VARIABLES.values()]
        )
        for r in data:
            w.writerow(
                [year, f"ACS 5-year {year - 4}-{year}", r[idx["NAME"]],
                 r[idx["state"]], r[idx["county"]],
                 *(r[idx[v]] for v in VARIABLES)]
            )

    print(f"Saved {len(data)} rows to {OUT_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
