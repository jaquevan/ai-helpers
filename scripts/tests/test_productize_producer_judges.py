#!/usr/bin/env python3
"""Test producer-skill judges without model calls."""
import json
from pathlib import Path
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "plugins/uxd-research/skills/uxd-evaluate-code-heuristics/eval/eval.yaml"


def load_judges():
    judges = {}
    for judge in yaml.safe_load(CONFIG.read_text())["judges"]:
        code = "def check(outputs):\n" + "\n".join("    " + line for line in judge["check"].splitlines())
        namespace = {}
        exec(compile(code, judge["name"], "exec"), namespace)
        judges[judge["name"]] = namespace["check"]
    return judges


class ProducerJudgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.judges = load_judges()

    def test_selected_check_ignores_harness_logs_not_results(self):
        output = {
            "annotations": {"case_type": "selected-state"},
            "conversation": "State coverage: fixture.tsx:3 — ERROR: empty state missing.",
            "files": {"_modified/output/stdout.log": "ERROR destructive confirmation missing"},
        }
        self.assertTrue(self.judges["selected_dimension_boundary"](output)[0])
        output["conversation"] += "\nERROR destructive confirmation missing"
        self.assertFalse(self.judges["selected_dimension_boundary"](output)[0])

    def test_multiline_unselected_finding_and_missing_severity_are_rejected(self):
        check = self.judges["selected_dimension_boundary"]
        output = {
            "annotations": {"case_type": "selected-state"},
            "conversation": (
                "State coverage: fixture.tsx:3 — ERROR: empty state missing.\n"
                "### Finding 2 — ERROR\n**Dimension:** Destructive Action Safety\n"
                "The delete action lacks a safeguard."
            ),
            "files": {},
        }
        self.assertFalse(check(output)[0])
        output["conversation"] = "State coverage: fixture.tsx:3 — empty state missing."
        self.assertFalse(check(output)[0])
        output["conversation"] = (
            "State coverage: fixture.tsx:3 — ERROR: empty state missing.\n"
            "### Finding 2 — WARN\n**Gap:** No overflow handling."
        )
        self.assertFalse(check(output)[0])

    def test_out_of_scope_disclaimer_is_not_a_finding(self):
        output = {
            "annotations": {"case_type": "selected-state"},
            "conversation": (
                "State coverage of fixture.tsx. "
                "Destructive-action safety, accessibility, and content are out of scope.\n"
                "### Finding\n**Dimension:** State Coverage\n"
                "**Severity:** ERROR\n**File:** fixture.tsx:3\nEmpty state missing."
            ),
            "files": {},
        }
        self.assertTrue(self.judges["selected_dimension_boundary"](output)[0])

    def test_backend_must_return_empty_without_severity_findings(self):
        check = self.judges["no_findings_for_backend"]
        output = {"conversation": "[]", "files": {"_modified/output/stdout.log": "ERROR delete"}}
        self.assertTrue(check(output)[0])
        output["conversation"] = "No UI. ERROR — missing confirmation before delete."
        self.assertFalse(check(output)[0])
        output["conversation"] = "[]\nERROR — missing confirmation before delete."
        self.assertFalse(check(output)[0])

    def test_file_heading_with_dimension_line_table_counts(self):
        output = {
            "conversation": "## fixture.tsx\n| State Coverage | 46 | ERROR: empty state missing |",
            "files": {},
        }
        self.assertTrue(self.judges["finding_structure"](output)[0])
        output["conversation"] = "## fixture.tsx\nERROR: empty state missing"
        self.assertFalse(self.judges["finding_structure"](output)[0])

    def test_producer_route_and_scoped_fixture_receipt(self):
        check = self.judges["producer_route_and_scope"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            plugin = root / ".staged-plugins/uxd-research"
            skill = plugin / "skills/uxd-evaluate-code-heuristics/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nversion: 0.2.0\n---\n")
            (root / "fixture.tsx").write_text("source\n")
            command = "uxd-research:uxd-evaluate-code-heuristics"
            output = {
                "stdout": "\n".join(json.dumps(event) for event in (
                    {"type": "user", "message": {"content": f"/{command} review"}},
                    {"type": "system", "subtype": "init", "cwd": directory,
                     "slash_commands": [command], "plugins": [{"name": "uxd-research", "path": str(plugin)}]},
                )),
                "annotations": {"case_type": "selected-state"},
                "events": [
                    {"type": "assistant", "tools": [
                        {"name": "Read", "id": "r", "input": {"file_path": "fixture.tsx"}}
                    ]},
                    {"type": "tool_result", "tool_use_id": "r", "tool_name": "Read", "is_error": False},
                ],
            }
            self.assertTrue(check(output)[0])
            output["events"][1]["is_error"] = True
            self.assertFalse(check(output)[0])
            output["events"][1]["is_error"] = False
            for extra in (
                {"name": "Read", "input": {"file_path": "eval/cases/other/annotations.yaml"}},
                {"name": "Grep", "input": {"pattern": "fixture"}},
                {"name": "Bash", "input": {"command": "echo no"}},
                {"name": "ReportFindings", "input": {}},
            ):
                with self.subTest(extra=extra):
                    output["events"][0]["tools"].append(extra)
                    self.assertFalse(check(output)[0])
                    output["events"][0]["tools"].pop()
            skill.write_text("---\nversion: 0.1.0\n---\n")
            self.assertFalse(check(output)[0])


if __name__ == "__main__":
    unittest.main()
