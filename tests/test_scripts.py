"""Run with: python3 -m unittest discover tests"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from to_prompt import already_said, build_prompt, is_sample_line
from validate import validate_input, validate_profile  # noqa: E402

EXAMPLE = ROOT / "examples" / "stubborn-professor"


def load(name):
    return json.loads((EXAMPLE / name).read_text(encoding="utf-8"))


class ValidateTest(unittest.TestCase):
    def setUp(self):
        self.source = load("input.json")
        self.profile = load("profile.json")

    def facet(self, fid):
        return next(f for f in self.profile["facets"] if f["id"] == fid)

    def assert_error(self, text):
        errors = validate_profile(self.profile, self.source).errors
        self.assertTrue(any(text in e for e in errors), errors)

    def test_example_is_valid(self):
        self.assertEqual(validate_input(self.source).errors, [])
        self.assertEqual(validate_profile(self.profile, self.source).errors, [])

    def test_all_eval_inputs_are_valid(self):
        for path in sorted((ROOT / "evals").glob("*/files/input.json")):
            with self.subTest(path=path.parent.parent.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(validate_input(data).errors, [])

    def test_missing_facet(self):
        self.profile["facets"].pop()
        self.assert_error("30 facet IDs")

    def test_unknown_evidence_id(self):
        self.facet("A4")["support_ids"].append("EV99")
        self.assert_error("EV99 is not in evidence")

    def test_assumed_item_cannot_raise_level(self):
        origin = {e["id"]: e["origin"] for e in self.profile["evidence"]}
        facet = next(f for f in self.profile["facets"] if f["support_ids"]
                     and f["tendency"] not in ("mixed", "unknown")
                     and all(origin[i] == "assumed" for i in f["support_ids"]))
        facet["evidence_level"] = "medium"
        self.assert_error(f"{facet['id']}: evidence_level 'medium' not allowed")

    def test_o6_stays_unknown(self):
        self.facet("O6").update(tendency="somewhat_high", evidence_level="low", support_ids=["EV01"])
        self.assert_error("O6 must stay unknown")

    def test_assumed_item_cannot_support_real_person(self):
        self.profile["subject"]["kind"] = "self"
        self.assert_error("cannot support a real person")

    def test_dropped_input_item(self):
        self.profile["evidence"] = [e for e in self.profile["evidence"] if e["id"] != "EV03"]
        self.assert_error("EV03 from the input is neither used nor rejected")


class PromptTest(unittest.TestCase):
    def setUp(self):
        self.profile = load("profile.json")

    def test_prompt_keeps_request_and_drops_bookkeeping(self):
        prompt = build_prompt(self.profile)
        self.assertIn(self.profile["subject"]["description"], prompt)
        self.assertIn(self.profile["avatar"]["do_not_portray"][0], prompt)
        self.assertNotIn("EV0", prompt)

    def test_character_prompt_leaves_out_what_models_would_act_out(self):
        prompt = build_prompt(self.profile)
        self.assertIn("語尾は", prompt)
        for heading in ("人物の核", "二面性", "場面ごとの反応の例"):
            self.assertNotIn(f"# {heading}", prompt)
        self.assertNotIn("例:", prompt)

    def test_settings_beyond_the_request_are_kept(self):
        profile = copy.deepcopy(self.profile)
        profile["subject"]["description"] = "頑固な老教授"
        profile["evidence"] = [
            {"id": "EV01", "origin": "setting", "text": "頑固である。"},
            {"id": "EV02", "origin": "setting", "text": "左足に古い傷がある。"},
        ]
        prompt = build_prompt(profile)
        self.assertIn("左足に古い傷がある。", prompt)
        self.assertNotIn("頑固である。", prompt)

    def test_setting_that_adds_a_fact_is_not_a_repeat(self):
        request = "左足に古い傷がある老教授"
        self.assertTrue(already_said("左足に古い傷がある。", request))
        self.assertFalse(already_said("左足に古い傷がある。傷のせいで走れない。", request))

    def test_quoted_speech_trait_is_not_a_sample(self):
        self.assertFalse(is_sample_line("語尾は「〜でございますわよ」。"))
        self.assertTrue(is_sample_line("例:「おはよう」"))
        self.assertTrue(is_sample_line("「本日はどうなさいましたの」"))

    def test_request_only_keeps_request_and_settings(self):
        prompt = build_prompt(self.profile, request_only=True)
        self.assertIn(self.profile["subject"]["description"], prompt)
        self.assertIn("# 決まっていること", prompt)
        self.assertNotIn("# 話し方", prompt)
        self.assertNotIn("# こう演じない", prompt)

    def test_request_only_has_no_effect_without_a_request(self):
        profile = copy.deepcopy(self.profile)
        profile["subject"]["kind"] = "self"
        self.assertEqual(build_prompt(profile), build_prompt(profile, request_only=True))

    def test_self_profile_keeps_traits_and_hides_description(self):
        profile = copy.deepcopy(self.profile)
        profile["subject"]["kind"] = "self"
        prompt = build_prompt(profile)
        self.assertNotIn(profile["subject"]["description"], prompt)
        self.assertIn(profile["avatar"]["core"][0]["trait"], prompt)
        self.assertIn(profile["avatar"]["behaviors"][0]["behavior"], prompt)
        self.assertIn("わからない", prompt)

    def test_older_profile_without_core_still_works(self):
        profile = copy.deepcopy(self.profile)
        del profile["avatar"]["core"]
        del profile["avatar"]["tensions"]
        self.assertIn(profile["subject"]["description"], build_prompt(profile))


if __name__ == "__main__":
    unittest.main()
