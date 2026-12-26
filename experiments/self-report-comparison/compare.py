#!/usr/bin/env python3
"""Compare skill profiles with self-reports, as set out in PROTOCOL.md.

Usage: python3 compare.py --reports DIR --profiles NAME=DIR [NAME=DIR ...]

DIR/<person>/self_report.json and DIR/<person>/profile.json. Prints JSON.
Only the standard library is needed.
"""
import argparse
import json
import random
from itertools import permutations
from pathlib import Path

LEVELS = ("low", "medium", "high", "defined")
SIDE = {"high": 1, "somewhat_high": 1, "low": -1, "somewhat_low": -1, "mixed": "mixed", "unknown": None}


def report_side(mean):
    return 1 if mean >= 3.5 else -1 if mean <= 2.5 else 0


def tally(profile, report):
    """Return (same direction, both directional) over the facets."""
    pairs = [(profile[f], report[f]) for f in report if profile[f] in (1, -1) and report[f] in (1, -1)]
    return sum(a == b for a, b in pairs), len(pairs)


def share(tallies):
    same, total = (sum(column) for column in zip(*tallies))
    return same / total if total else None


def rounded(value):
    return None if value is None else round(value, 3)


def interval(tallies, rng, rounds=10000):
    values = sorted(v for v in (share(rng.choices(tallies, k=len(tallies))) for _ in range(rounds)) if v is not None)
    if not values:
        return None
    return [round(values[int(len(values) * q)], 3) for q in (0.025, 0.975)]


def permutation_p(profiles, reports, people, rng, rounds=10000):
    """Chance of agreement this high when self-reports are dealt out at random."""
    grid = {(a, b): tally(profiles[a], reports[b]) for a in people for b in people}
    observed = share([grid[p, p] for p in people])
    if observed is None:
        return None
    orders = list(permutations(people)) if len(people) <= 8 else [rng.sample(people, len(people)) for _ in range(rounds)]
    dealt = (share([grid[a, b] for a, b in zip(people, order)]) for order in orders)
    hits = sum(value is not None and value >= observed - 1e-12 for value in dealt)
    return hits / len(orders) if len(people) <= 8 else (hits + 1) / (len(orders) + 1)


def analyse(raw, reports, domain_reports, people, rng):
    sides = {p: {f["id"]: SIDE[f["tendency"]] for f in raw[p]["facets"]} for p in people}
    own = [tally(sides[p], reports[p]) for p in people]
    others = [tally(sides[a], reports[b]) for a in people for b in people if a != b]
    cells = [(p, f) for p in people for f in reports[p]]
    values = [sides[p][f] for p, f in cells]
    directional = [(p, f) for p, f in cells if sides[p][f] in (1, -1)]
    levels = {(p, f["id"]): f["evidence_level"] for p in people for f in raw[p]["facets"]}
    by_level = {}
    for level in LEVELS:
        rated = [(p, f) for p, f in directional if levels[p, f] == level]
        both = [(p, f) for p, f in rated if reports[p][f]]
        if rated:
            by_level[level] = {"rated": len(rated), "self_report_directional": len(both),
                               "same_direction": sum(sides[p][f] == reports[p][f] for p, f in both)}
    domains = [tally({d["id"]: SIDE[d["tendency"]] for d in raw[p]["domains"]}, domain_reports[p]) for p in people]
    return {
        "direction_agreement": rounded(share(own)), "facets_compared": sum(n for _, n in own),
        "interval_95_by_person": interval(own, rng), "baseline_other_people": rounded(share(others)),
        "difference": None if None in (share(own), share(others)) else rounded(share(own) - share(others)),
        "permutation_p": permutation_p(sides, reports, people, rng),
        "per_person": {p: list(t) for p, t in zip(people, own)},
        "coverage": round(sum(v is not None for v in values) / len(values), 3),
        "ratings": {"higher": values.count(1), "lower": values.count(-1),
                    "mixed": values.count("mixed"), "unknown": values.count(None)},
        "directional_where_self_report_is_middle": round(
            sum(reports[p][f] == 0 for p, f in directional) / len(directional), 3) if directional else None,
        "by_evidence_level": by_level,
        "domains_same_direction": [sum(column) for column in zip(*domains)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--profiles", nargs="+", required=True, metavar="NAME=DIR")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    people = sorted(p.parent.name for p in args.reports.glob("*/self_report.json"))
    reports, domain_reports = {}, {}
    for p in people:
        means = {f["id"]: f["mean"] for f in json.loads((args.reports / p / "self_report.json").read_text())["facets"]}
        reports[p] = {f: report_side(m) for f, m in means.items()}
        groups = {d: [m for f, m in means.items() if f[0] == d] for d in "NEOAC"}
        domain_reports[p] = {d: report_side(sum(g) / len(g)) for d, g in groups.items()}
    raw, result = {}, {}
    for spec in args.profiles:
        name, folder = spec.split("=", 1)
        raw[name] = {p: json.loads((Path(folder) / p / "profile.json").read_text(encoding="utf-8")) for p in people}
        result[name] = analyse(raw[name], reports, domain_reports, people, random.Random(args.seed))
    if len(raw) == 2:
        a, b = raw.values()
        pairs = [(SIDE[x["tendency"]], SIDE[y["tendency"]]) for p in people for x, y in
                 zip(sorted(a[p]["facets"], key=lambda f: f["id"]), sorted(b[p]["facets"], key=lambda f: f["id"]))
                 if x["id"] != "O6"]
        result["between_judges"] = {"facets": len(pairs), "same_rating": sum(x == y for x, y in pairs),
                                    "opposite": sum(x in (1, -1) and y in (1, -1) and x != y for x, y in pairs)}
    print(json.dumps({"people": len(people), "results": result}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
