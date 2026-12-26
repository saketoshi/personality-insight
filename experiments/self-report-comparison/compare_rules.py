#!/usr/bin/env python3
"""Precision, facets found and opposite ratings per run, as set out in PROTOCOL-2.md.

Usage: python3 compare_rules.py --reports DIR --profiles NAME=DIR [NAME=DIR ...]
"""
import argparse
import json
from pathlib import Path

from compare import SIDE, report_side


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--profiles", nargs="+", required=True, metavar="NAME=DIR")
    args = parser.parse_args()
    reports = {p.parent.name: {f["id"]: report_side(f["mean"]) for f in json.loads(p.read_text())["facets"]}
               for p in sorted(args.reports.glob("*/self_report.json"))}
    result = {}
    for spec in args.profiles:
        name, folder = spec.split("=", 1)
        pairs = []
        for person, report in reports.items():
            profile = json.loads((Path(folder) / person / "profile.json").read_text(encoding="utf-8"))
            pairs += [(SIDE[f["tendency"]], report[f["id"]]) for f in profile["facets"] if f["id"] in report]
        rated = [(a, b) for a, b in pairs if a in (1, -1)]
        found = sum(a == b for a, b in rated)
        result[name] = {
            "directional_ratings": len(rated), "found": found, "precision": round(found / len(rated), 3) if rated else None,
            "self_report_middle": sum(b == 0 for _, b in rated),
            "opposite_skill_higher": sum(a == 1 and b == -1 for a, b in rated),
            "opposite_skill_lower": sum(a == -1 and b == 1 for a, b in rated),
            "mixed": sum(a == "mixed" for a, _ in pairs), "unknown": sum(a is None for a, _ in pairs),
            "self_report_directional": sum(b != 0 for _, b in pairs), "facets": len(pairs)}
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
