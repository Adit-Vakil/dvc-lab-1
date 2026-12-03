"""Build the complete-case dataset and report how many rows were excluded."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.destination.resolve():
        parser.error("source and destination must be different files")

    missing = Counter()
    retained = []
    with args.source.open(encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source)
        fields = rows.fieldnames
        if not fields or not {"CREDIT_LIMIT", "MINIMUM_PAYMENTS"}.issubset(fields):
            parser.error("source is missing the expected credit-card columns")
        for row in rows:
            if None in row or None in row.values():
                parser.error(f"wrong number of fields on line {rows.line_num}")
            empty = [name for name, value in row.items() if not value.strip()]
            missing.update(empty)
            if not empty:
                retained.append(row)

    with args.destination.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(retained)
    print(json.dumps({
        "rows_retained": len(retained),
        "missing_values_by_column": dict(sorted(missing.items())),
    }, indent=2))


if __name__ == "__main__":
    main()
