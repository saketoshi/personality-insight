"""Contract tests. The schema tests need the jsonschema package and are skipped without it."""
import copy
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "experiments" / "self-report-comparison"))

from compare import analyse  # noqa: E402
from to_prompt import build_prompt  # noqa: E402
from validate import (CONTEXTS, FACETS, FICTION_ORIGINS, LEVELS, ORIGINS, SELF_ORIGINS,  # noqa: E402
                      TENDENCIES, validate_input, validate_profile)

try:
    import jsonschema
except ImportError:
    jsonschema = None


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


INPUT_SCHEMA = load("schemas/input-1.0.schema.json")
PROFILE_SCHEMA = load("schemas/profile-0.4.0.schema.json")
REPORT_SCHEMA = load("schemas/self-report-0.1-experimental.schema.json")


def make_input(items, kind="self"):
    return {"input_version": "1.0", "subject": {"kind": kind, "name": None, "description": ""}, "source": {},
            "items": [{"id": f"EV{n:02d}", "origin": origin, "context": context, "date": None, "text": text}
                      for n, (origin, context, text) in enumerate(items, 1)]}


def make_profile(source, rated=None):
    """Build a profile where only the facets in `rated` are known."""
    facets = [{"id": f, "tendency": "unknown", "evidence_level": "none", "support_ids": [], "counter_ids": []}
              for f in FACETS]
    for facet in facets:
        facet.update((rated or {}).get(facet["id"], {}))
    domains = [{"id": d, "tendency": "unknown", "evidence_level": "none",
                "assessed_facets": sum(f["id"][0] == d and f["tendency"] != "unknown" for f in facets)}
               for d in "NEOAC"]
    return {"schema_version": "0.4.0", "subject": source["subject"], "source": source["source"], "summary": "",
            "evidence": [dict(item, facets=[]) for item in source["items"]], "rejected": [],
            "domains": domains, "facets": facets, "limitations": []}


def rating(tendency, level, support, counter=()):
    return {"tendency": tendency, "evidence_level": level, "support_ids": list(support), "counter_ids": list(counter)}


class RulesTest(unittest.TestCase):
    def errors(self, items, rated, kind="self"):
        source = make_input(items, kind)
        return validate_profile(make_profile(source, rated), source).errors

    def test_everything_unknown_is_valid(self):
        self.assertEqual(self.errors([("self_report", "work", "短い記録")], {}), [])

    def test_contradiction_is_mixed_and_keeps_both_sides(self):
        items = [("self_report", "work", "資料は並べて置く"), ("self_report", "home", "部屋は散らかったまま")]
        self.assertEqual(self.errors(items, {"C2": rating("mixed", "medium", ["EV01"], ["EV02"])}), [])

    def test_repeats_in_one_context_stay_low(self):
        items = [("self_report", "work", f"{n}回目の記録") for n in range(1, 6)]
        ids = [f"EV{n:02d}" for n in range(1, 6)]
        self.assertEqual(self.errors(items, {"C5": rating("somewhat_high", "low", ids)}), [])
        self.assertTrue(self.errors(items, {"C5": rating("somewhat_high", "medium", ids)}))

    def test_several_contexts_allow_more(self):
        items = [("self_report", context, "続けた") for context in ("work", "home", "leisure", "study")]
        ids = ["EV01", "EV02", "EV03", "EV04"]
        self.assertEqual(self.errors(items, {"C5": rating("high", "high", ids)}), [])

    def test_assumed_never_rises_above_low(self):
        items = [("assumed", context, "補った行動") for context in ("work", "home", "leisure", "study")]
        ids = ["EV01", "EV02", "EV03", "EV04"]
        self.assertEqual(self.errors(items, {"E3": rating("somewhat_high", "low", ids)}, "fictional"), [])
        self.assertTrue(self.errors(items, {"E3": rating("high", "high", ids)}, "fictional"))

    def test_assumed_cannot_support_a_real_person(self):
        self.assertTrue(self.errors([("assumed", "work", "推測")], {"E3": rating("somewhat_high", "low", ["EV01"])}))

    def test_mixed_languages_are_kept_as_written(self):
        items = [("original_text", "work", "I'll double-check it, 念のため。"), ("original_text", "home", "Encore à ranger… 😅")]
        self.assertEqual(self.errors(items, {"C6": rating("somewhat_high", "low", ["EV01"])}), [])

    def test_unknown_version_is_reported(self):
        source = make_input([("self_report", "work", "記録")])
        profile = make_profile(source)
        source["input_version"], profile["schema_version"] = "9.0", "9.0"
        self.assertTrue(any("input_version" in w for w in validate_input(source).warnings))
        self.assertTrue(any("schema_version" in w for w in validate_profile(profile).warnings))


class SchemaMatchesScriptTest(unittest.TestCase):
    def test_fixed_lists_are_the_same(self):
        item = INPUT_SCHEMA["properties"]["items"]["items"]["properties"]
        self.assertEqual(set(item["origin"]["enum"]), ORIGINS)
        self.assertEqual(set(item["context"]["enum"]), CONTEXTS)
        properties = PROFILE_SCHEMA["properties"]
        evidence = properties["evidence"]["items"]["properties"]
        self.assertEqual(set(evidence["origin"]["enum"]), SELF_ORIGINS | FICTION_ORIGINS)
        facet = properties["facets"]["items"]["properties"]
        self.assertEqual(facet["id"]["enum"], FACETS)
        self.assertEqual(set(facet["tendency"]["enum"]), TENDENCIES)
        self.assertEqual(facet["evidence_level"]["enum"], LEVELS)


class ComparisonTest(unittest.TestCase):
    def test_people_without_any_direction_are_still_reported(self):
        profile = make_profile(make_input([("self_report", "work", "記録")]))
        people = ["P01", "P02"]
        sides = {p: {f: 0 for f in FACETS if f != "O6"} for p in people}
        result = analyse({p: profile for p in people}, sides, {p: {d: 0 for d in "NEOAC"} for p in people},
                         people, random.Random(1))
        self.assertIsNone(result["direction_agreement"])
        self.assertIsNone(result["permutation_p"])
        self.assertEqual(result["coverage"], 0)
        self.assertEqual(result["ratings"]["unknown"], 58)


class FixtureTest(unittest.TestCase):
    PAIRS = sorted((ROOT / "examples").glob("*/profile.json"))

    def test_examples_follow_the_rules(self):
        for path in self.PAIRS:
            with self.subTest(path.parent.name):
                source = json.loads(path.with_name("input.json").read_text(encoding="utf-8"))
                profile = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(validate_input(source).errors, [])
                self.assertEqual(validate_profile(profile, source).errors, [])

    @unittest.skipUnless(jsonschema, "needs jsonschema")
    def test_files_match_the_schemas(self):
        experiment = ROOT / "experiments" / "self-report-comparison"
        groups = [(INPUT_SCHEMA, [*ROOT.glob("examples/*/input.json"), *ROOT.glob("evals/*/files/input.json"),
                                  *experiment.glob("data*/people/*/input.json")]),
                  (PROFILE_SCHEMA, [*self.PAIRS, *experiment.glob("data*/*/*/profile.json")]),
                  (REPORT_SCHEMA, [*experiment.glob("data*/people/*/self_report.json")])]
        for schema, paths in groups:
            jsonschema.Draft202012Validator.check_schema(schema)
            self.assertTrue(paths)
            for path in paths:
                with self.subTest(str(path.relative_to(ROOT))):
                    jsonschema.validate(json.loads(path.read_text(encoding="utf-8")), schema)

    @unittest.skipUnless(jsonschema, "needs jsonschema")
    def test_schema_refuses_unlisted_values_and_ignores_extra_fields(self):
        profile = load("examples/synthetic-self/profile.json")
        extra = copy.deepcopy(profile)
        extra["added_later"] = True
        jsonschema.validate(extra, PROFILE_SCHEMA)
        profile["facets"][0]["tendency"] = "medium"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(profile, PROFILE_SCHEMA)

    def test_converter_leaves_the_profile_unchanged(self):
        profile = load("examples/stubborn-professor/profile.json")
        before = copy.deepcopy(profile)
        build_prompt(profile)
        self.assertEqual(profile, before)


if __name__ == "__main__":
    unittest.main()
