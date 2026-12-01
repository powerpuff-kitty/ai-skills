import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("dns_plan", ROOT / "scripts/check_dns_plan.py")
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)


def fixture(stem="app"):
    before, digest = HELPER.read_json(ROOT / "tests/fixtures" / (stem + "-before.json"))
    after, _ = HELPER.read_json(ROOT / "tests/fixtures" / (stem + "-after.json"))
    plan, _ = HELPER.read_json(ROOT / "tests/fixtures" / (stem + "-scope.json"))
    return before, after, plan, digest


class DnsPlanTests(unittest.TestCase):
    def test_app_and_additive_mail_changes_pass(self):
        for stem in ("app", "mail"):
            with self.subTest(stem=stem):
                self.assertEqual(HELPER.assess(*fixture(stem))[1], 0)

    def test_unrelated_mail_change_fails(self):
        before, after, plan, digest = fixture()
        after["records"][0]["values"] = ["10 other-mail.example.test."]
        report, code = HELPER.assess(before, after, plan, digest)
        self.assertEqual(code, 1)
        self.assertIn({"name": "example.test.", "type": "MX"}, report["mismatched_rrsets"])

    def test_additive_txt_cannot_remove_existing_verification(self):
        before, after, plan, digest = fixture("mail")
        after["records"][2]["values"] = ["NewMailVerification=Def456"]
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 1)

    def test_txt_case_is_not_normalized_away(self):
        before, after, plan, digest = fixture()
        after["records"][1]["values"] = [after["records"][1]["values"][0].lower()]
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 1)

    def test_owner_case_and_value_order_do_not_create_changes(self):
        before, after, plan, digest = fixture("mail")
        after["records"][2]["name"] = "ACCOUNTS.EXAMPLE.TEST."
        after["records"][2]["values"].reverse()
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 0)

    def test_before_hash_drift_is_a_conflict(self):
        before, after, plan, digest = fixture()
        self.assertEqual(HELPER.assess(before, after, plan, "0" * 64)[1], 1)

    def test_unlisted_ttl_or_provider_flag_change_fails(self):
        before, after, plan, digest = fixture()
        after["records"][0]["ttl"] = 60
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 1)
        before, after, plan, digest = fixture()
        after["records"][-1]["attributes"]["proxied"] = True
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 1)

    def test_provider_attribute_types_are_preserved(self):
        before, after, plan, digest = fixture()
        after["records"][-1]["attributes"]["proxied"] = 0
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 1)

    def test_explicit_remove_is_supported_without_extra_permission_gate(self):
        before, _, plan, digest = fixture()
        after = copy.deepcopy(before)
        removed = after["records"].pop(0)
        plan["changes"] = [{"action": "remove", "name": removed["name"], "type": removed["type"]}]
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 0)

    def test_noop_plan_is_valid(self):
        before, _, plan, digest = fixture()
        plan["changes"] = []
        self.assertEqual(HELPER.assess(before, copy.deepcopy(before), plan, digest)[1], 0)

    def test_duplicate_rrset_or_operations_are_unavailable(self):
        before, after, plan, digest = fixture()
        after["records"].append(copy.deepcopy(after["records"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            HELPER.assess(before, after, plan, digest)
        before, after, plan, digest = fixture()
        plan["changes"].append(copy.deepcopy(plan["changes"][0]))
        with self.assertRaisesRegex(ValueError, "one explicit"):
            HELPER.assess(before, after, plan, digest)

    def test_zone_suffix_attack_and_boolean_ttl_are_unavailable(self):
        before, after, plan, digest = fixture()
        after["records"][-1]["name"] = "appexample.test."
        with self.assertRaisesRegex(ValueError, "outside"):
            HELPER.assess(before, after, plan, digest)
        before, after, plan, digest = fixture()
        after["records"][-1]["ttl"] = True
        with self.assertRaisesRegex(ValueError, "integer"):
            HELPER.assess(before, after, plan, digest)

    def test_cname_conflict_fails_even_when_declared(self):
        before, after, plan, digest = fixture()
        extra = {"name": "app.example.test.", "type": "A", "ttl": 300, "values": ["192.0.2.10"]}
        after["records"].append(extra)
        plan["changes"].append({"action": "set", "record": extra})
        report, code = HELPER.assess(before, after, plan, digest)
        self.assertEqual(code, 1)
        self.assertTrue(any("CNAME coexists" in x for x in report["failures"]))

    def test_apex_flattening_is_not_silently_certified(self):
        before, after, plan, digest = fixture()
        record = {"name": "example.test.", "type": "CNAME", "ttl": 300, "values": ["edge.example.test."]}
        after["records"] = [record]
        plan["changes"] = [{"action": "remove", "name": x["name"], "type": x["type"]} for x in before["records"]]
        plan["changes"].append({"action": "set", "record": record})
        self.assertEqual(HELPER.assess(before, after, plan, digest)[1], 1)

    def test_cli_pass_conflict_and_unavailable(self):
        before_path = ROOT / "tests/fixtures/app-before.json"
        good_path = ROOT / "tests/fixtures/app-after.json"
        plan_path = ROOT / "tests/fixtures/app-scope.json"
        def run(path):
            done = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/check_dns_plan.py"), str(before_path), str(path), str(plan_path)], text=True, capture_output=True)
            return done.returncode, json.loads(done.stdout)["status"]
        self.assertEqual(run(good_path), (0, "pass"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "after.json"
            _, after, _, _ = fixture()
            after["records"][0]["values"] = ["10 other-mail.example.test."]
            path.write_text(json.dumps(after))
            self.assertEqual(run(path), (1, "conflict"))
            for payload in ('{"format_version":true}', '{"x":NaN}', '{"x":1,"x":2}', '{'):
                path.write_text(payload)
                self.assertEqual(run(path), (2, "unavailable"))
            self.assertEqual(run(Path(tmp) / "missing.json"), (2, "unavailable"))


if __name__ == "__main__":
    unittest.main()
