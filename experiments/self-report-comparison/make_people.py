#!/usr/bin/env python3
"""Draw synthetic people: hidden facet levels, simulated self-reports and message topics.

Usage: python3 make_people.py OUTPUT_DIR [--seed 20261226] [--people 8]
"""
import argparse
import json
import random
from pathlib import Path

FACETS = [d + str(n) for d in "NEOAC" for n in range(1, 7) if d + str(n) != "O6"]
MONTHS = ["2026-08", "2026-09", "2026-10", "2026-11"]
TOPICS = [
    ("work", "a deadline this week"), ("work", "a message to a colleague"),
    ("work", "something that went wrong at work"), ("work", "a meeting"),
    ("work", "being offered an extra task"), ("work", "a dull routine task"),
    ("work", "feedback from a boss or customer"), ("study", "learning something new"),
    ("study", "a test or certificate"), ("study", "a topic that came up in the news of science"),
    ("home", "tidying or not tidying"), ("home", "a repair or broken appliance"),
    ("home", "money and a purchase"), ("home", "a free evening"), ("home", "sleep or mornings"),
    ("home", "cooking or ordering food"), ("close_relationships", "a disagreement at home"),
    ("close_relationships", "a friend who asked for help"), ("close_relationships", "a present for someone"),
    ("close_relationships", "a relative's visit"), ("close_relationships", "an old friend who got in touch"),
    ("group_social", "an invitation to a party or drinks"), ("group_social", "a neighbourhood duty"),
    ("group_social", "a queue, a crowd or a stranger"), ("group_social", "speaking in front of people"),
    ("leisure", "a trip"), ("leisure", "a book, film or music"), ("leisure", "a hobby"),
    ("leisure", "sport or exercise"), ("leisure", "a weekend plan that changed"),
    ("leisure", "a game or competition"), ("leisure", "something handmade or artistic"),
]


def clip(value):
    return min(5, max(1, value))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--people", type=int, default=8)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    for number in range(1, args.people + 1):
        person = f"P{number:02d}"
        folder = args.output / person
        folder.mkdir(parents=True, exist_ok=True)
        domain = {d: rng.gauss(3, 0.7) for d in "NEOAC"}
        levels = {f: clip(domain[f[0]] + rng.gauss(0, 0.6)) for f in FACETS}
        answers = {f: [clip(round(levels[f] + rng.gauss(0, 0.8))) for _ in range(4)] for f in FACETS}
        report = {
            "self_report_version": "0.1-experimental", "instrument": "simulated, IPIP-NEO-120 facet structure",
            "synthetic": True, "subject_ref": person, "completed": "2026-12",
            "scale": {"min": 1, "max": 5, "direction": "higher means more of the facet; reverse items already turned"},
            "facets": [{"id": f, "items": 4, "answered": 4, "mean": sum(a) / 4} for f, a in answers.items()],
        }
        topics = [{"id": f"EV{i:02d}", "context": c, "topic": t, "date": rng.choice(MONTHS)}
                  for i, (c, t) in enumerate(rng.sample(TOPICS, 24), 1)]
        for name, data in (("levels.json", {f: round(v) for f, v in levels.items()}),
                           ("self_report.json", report), ("topics.json", topics)):
            (folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
