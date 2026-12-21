"""Turn the saved Firecrawl scrape of the Wikipedia page
"List of largest companies in the United States by revenue"
into a CSV of its first table (the 100 largest public companies).

Method: Firecrawl scrape tool (firecrawl_scrape, markdown format).
Input:  workshop-03/data/largest_companies_scrape.json  (Firecrawl result, unchanged)
Output: workshop-03/data/largest_companies.csv

Cell values are kept as the page shows them. Only markdown markup is
removed: links become their text, and the up/down arrow image in
"Revenue growth" is moved into its own column, "Revenue growth
direction", using the image's alt text ("Increase" or "Decrease"),
because the page shows the sign of growth with that arrow and not
with a minus sign.

Run from the repo root:
  .venv/bin/python workshop-03/pulls/largest_companies.py
"""

import csv
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "workshop-03" / "data" / "largest_companies_scrape.json"
OUT = REPO_ROOT / "workshop-03" / "data" / "largest_companies.csv"

IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
LINK = re.compile(r"\[([^\]]*)\]\((?:[^()]|\([^)]*\))*\)")


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def clean(cell: str) -> str:
    cell = LINK.sub(r"\1", cell)
    cell = cell.replace("<br>", " ")
    return re.sub(r"\s+", " ", cell).strip()


def main() -> None:
    lines = json.loads(SRC.read_text())["markdown"].splitlines()

    # First markdown table on the page.
    start = next((i for i, l in enumerate(lines) if l.startswith("|")), None)
    if start is None:
        sys.exit("No table found in the scrape. Nothing saved.")
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    table = lines[start:end]

    header = [clean(h) for h in split_row(table[0])]
    rows = [split_row(l) for l in table[2:]]  # skip the --- separator
    if not rows:
        sys.exit("The table has no rows. Nothing saved.")

    g = header.index("Revenue growth")
    out_header = header[: g + 1] + ["Revenue growth direction"] + header[g + 1 :]

    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(out_header)
        for r in rows:
            if len(r) != len(header):
                sys.exit(f"Row has {len(r)} cells, header has {len(header)}: {r[:2]}")
            arrows = IMAGE.findall(r[g])
            direction = arrows[0] if arrows else ""
            cells = [clean(IMAGE.sub("", c)) for c in r]
            w.writerow(cells[: g + 1] + [direction] + cells[g + 1 :])

    print(f"Saved {len(rows)} rows to {OUT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
