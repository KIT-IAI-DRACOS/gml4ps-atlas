"""Print a short summary of the GML4PS Atlas data (data/gml4ps_atlas_papers.csv)."""
import csv
from collections import Counter
from pathlib import Path

CSV = Path(__file__).parent / "data" / "gml4ps_atlas_papers.csv"


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
    print(f"GML4PS Atlas: {len(rows)} papers")
    tags = Counter(t.strip() for r in rows for t in r["Manual Tags"].split(";") if t.strip())
    for tag, n in tags.most_common():
        print(f"  {tag}: {n}")
    years = Counter(r["Publication Year"] for r in rows)
    print("Papers per year:", dict(sorted(years.items())))


if __name__ == "__main__":
    main()
