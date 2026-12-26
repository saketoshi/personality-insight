#!/usr/bin/env python3
"""Check personality-insight input and profile JSON against the rules in SKILL.md.

Usage:
  python3 scripts/validate.py input.json
  python3 scripts/validate.py profile.json [--input input.json]

The file kind is detected from its content. Exit code 0 means no errors.
Warnings point at things worth a look but do not fail the check.
No third-party packages are needed.
"""
import argparse
import json
import re
import sys

FACETS = [d + str(n) for d in "NEOAC" for n in range(1, 7)]
TENDENCIES = {"high", "somewhat_high", "mixed", "somewhat_low", "low", "unknown"}
LEVELS = ["none", "low", "medium", "high", "defined"]
SELF_ORIGINS = {"self_report", "original_text", "memory_summary"}
FICTION_ORIGINS = {"setting", "depicted", "assumed"}
ORIGINS = SELF_ORIGINS | FICTION_ORIGINS | {"other"}
CONTEXTS = {"work", "study", "home", "close_relationships", "group_social",
            "leisure", "adventure", "general"}
INPUT_VERSIONS = {"1.0"}
SCHEMA_VERSIONS = {"0.4.0"}
DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, message):
        self.errors.append(message)

    def warn(self, message):
        self.warnings.append(message)


def check_items(items, report):
    seen = set()
    for item in items:
        eid = item.get("id", "")
        if not re.fullmatch(r"EV\d{2,}", eid):
            report.error(f"bad evidence id: {eid!r}")
        if eid in seen:
            report.error(f"duplicate evidence id: {eid}")
        seen.add(eid)
        if item.get("origin") not in ORIGINS:
            report.error(f"{eid}: unknown origin {item.get('origin')!r}")
        if item.get("context") not in CONTEXTS:
            report.error(f"{eid}: unknown context {item.get('context')!r}")
        if not item.get("text"):
            report.error(f"{eid}: empty text")
        date = item.get("date")
        if date is not None and not DATE.match(str(date)):
            report.error(f"{eid}: date must look like 2025, 2025-03 or 2025-03-04")


def check_subject(data, report):
    kind = data.get("subject", {}).get("kind")
    if kind not in ("self", "fictional"):
        report.error("subject.kind must be 'self' or 'fictional'")
    return kind


def check_version(data, field, known, report):
    if data.get(field) not in known:
        report.warn(f"{field} {data.get(field)!r} is not one this script knows ({', '.join(sorted(known))}); see docs/contract.md")


def validate_input(data):
    report = Report()
    check_version(data, "input_version", INPUT_VERSIONS, report)
    kind = check_subject(data, report)
    items = data.get("items")
    if not isinstance(items, list):
        report.error("items must be a list")
        return report
    check_items(items, report)
    for item in items:
        usable = SELF_ORIGINS if kind == "self" else FICTION_ORIGINS
        if item.get("origin") in ORIGINS and item["origin"] not in usable:
            report.warn(f"{item['id']}: origin {item['origin']!r} will be rejected for kind {kind!r}")
    if kind == "fictional" and not any(i.get("origin") in ("setting", "depicted") for i in items):
        report.warn("no setting or depicted item: the whole character is assumed")
    return report


def expected_levels(facet, evidence, kind):
    """Return the evidence levels the table in SKILL.md section 4 allows."""
    if facet["tendency"] == "unknown":
        return {"none"}
    ids = set(facet["support_ids"])
    if facet["tendency"] == "mixed":
        ids |= set(facet["counter_ids"])
    items = [evidence[i] for i in ids if i in evidence]
    solid = [i for i in items if i["origin"] != "assumed"]
    contexts = {i["context"] for i in solid} - {"general"}
    allowed = {"low"}
    if len(solid) >= 2 and len(contexts) >= 2:
        allowed.add("medium")
        if len(solid) >= 4:
            allowed.add("high")
    if kind == "fictional" and any(i["origin"] == "setting" for i in items):
        allowed.add("defined")
    return allowed


def validate_profile(data, source=None):
    report = Report()
    kind = check_subject(data, report)
    for key in ("schema_version", "summary", "evidence", "rejected", "domains", "facets", "limitations"):
        if key not in data:
            report.error(f"missing field: {key}")
    if report.errors:
        return report
    check_version(data, "schema_version", SCHEMA_VERSIONS, report)

    check_items(data["evidence"], report)
    evidence = {e["id"]: e for e in data["evidence"]}
    for item in data["evidence"]:
        if kind == "self" and item.get("origin") not in SELF_ORIGINS:
            report.error(f"{item['id']}: origin {item.get('origin')!r} cannot support a real person")

    facets = {f["id"]: f for f in data["facets"]}
    if sorted(facets) != sorted(FACETS) or len(data["facets"]) != 30:
        report.error("facets must hold each of the 30 facet IDs exactly once")
        return report
    for fid, facet in facets.items():
        if facet["tendency"] not in TENDENCIES:
            report.error(f"{fid}: unknown tendency {facet['tendency']!r}")
            continue
        for eid in facet["support_ids"] + facet["counter_ids"]:
            if eid not in evidence:
                report.error(f"{fid}: {eid} is not in evidence")
        level = facet["evidence_level"]
        allowed = expected_levels(facet, evidence, kind)
        if level not in allowed:
            report.error(f"{fid}: evidence_level {level!r} not allowed here, expected one of {sorted(allowed)}")
        if level == "low" and facet["tendency"] in ("high", "low"):
            report.error(f"{fid}: low evidence cannot give {facet['tendency']!r}")
    if facets["O6"]["tendency"] != "unknown":
        report.error("O6 must stay unknown")

    if [d["id"] for d in data["domains"]] != list("NEOAC"):
        report.error("domains must be N, E, O, A, C in order")
    for domain in data["domains"]:
        assessed = sum(1 for f in FACETS if f[0] == domain["id"] and facets[f]["tendency"] != "unknown")
        if domain["assessed_facets"] != assessed:
            report.error(f"domain {domain['id']}: assessed_facets should be {assessed}")
        if (assessed < 4) != (domain["tendency"] == "unknown"):
            report.error(f"domain {domain['id']}: unknown exactly when fewer than four facets are assessed")

    if "avatar" in data:
        check_avatar(data["avatar"], facets, evidence, report)
    if source is not None:
        check_against_input(data, source, report)
    return report


def check_avatar(avatar, facets, evidence, report):
    for part in ("core", "tensions", "behaviors"):
        for n, item in enumerate(avatar.get(part, []), 1):
            for eid in item.get("evidence_ids", []):
                if eid not in evidence:
                    report.error(f"avatar.{part}[{n}]: {eid} is not in evidence")
            for fid in item.get("facet_ids", []):
                if fid not in facets:
                    report.error(f"avatar.{part}[{n}]: unknown facet {fid}")
    if not 3 <= len(avatar.get("core", [])) <= 5:
        report.warn("avatar.core should hold three to five traits")
    if any(not c.get("shows_as") for c in avatar.get("core", [])):
        report.warn("a core trait has no shows_as, so it will hardly show in small talk")
    text = json.dumps({k: avatar.get(k) for k in ("core", "tensions", "behaviors")}, ensure_ascii=False)
    if "補完" in text or "assumed" in text:
        report.warn("avatar texts contain a provenance note such as 補完")
    listed = set(avatar.get("undecided", {}).get("facet_ids", []))
    unknown = {f for f in FACETS if facets[f]["tendency"] == "unknown" and f != "O6"}
    if listed != unknown:
        report.error(f"avatar.undecided.facet_ids differs from the unknown facets: {sorted(listed ^ unknown)}")


def check_against_input(data, source, report):
    given = {i["id"]: i for i in source["items"]}
    used = {e["id"] for e in data["evidence"]}
    rejected = {r["id"] for r in data["rejected"]}
    for eid in sorted((used | rejected) - set(given)):
        report.error(f"{eid} is not in the input")
    for eid in sorted(set(given) - used - rejected):
        report.error(f"{eid} from the input is neither used nor rejected")
    for item in data["evidence"]:
        original = given.get(item["id"])
        if original is None:
            continue
        if item["origin"] != original["origin"]:
            report.error(f"{item['id']}: origin was changed")
        if item["text"] != original["text"]:
            report.warn(f"{item['id']}: text differs from the input")
        if item["context"] != original["context"]:
            report.warn(f"{item['id']}: context was relabelled")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file")
    parser.add_argument("--input", help="the input the profile was judged from")
    args = parser.parse_args()
    data = load(args.file)
    if "facets" in data:
        report = validate_profile(data, load(args.input) if args.input else None)
    else:
        report = validate_input(data)
    for message in report.errors:
        print(f"ERROR   {message}")
    for message in report.warnings:
        print(f"warning {message}")
    if not report.errors:
        print(f"OK: {args.file}")
    sys.exit(1 if report.errors else 0)


if __name__ == "__main__":
    main()
