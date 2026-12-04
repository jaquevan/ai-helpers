#!/usr/bin/env python3
"""Unit tests for Productize's deterministic harness judges."""
import json
from pathlib import Path
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "plugins/uxd-assist/workflows/uxd-productize-review/eval/eval.yaml"
WORKFLOW = "plugins/uxd-assist/workflows/uxd-productize-review/SKILL.md"
RECORD = "artifacts/X/productize/run/run.md"
CHECK = "artifacts/X/productize/run/checks/state-coverage.md"
SOURCE = "checks/catalog.tsx"
RUBRIC = "plugins/uxd-research/skills/uxd-evaluate-code-heuristics/references/evaluation-rubric.md"


def load_judges():
    config = yaml.safe_load(CONFIG.read_text())
    judges = {}
    for judge in config["judges"]:
        source = "def check(outputs):\n" + "\n".join(
            "    " + line for line in judge["check"].splitlines()
        )
        namespace = {}
        exec(compile(source, judge["name"], "exec"), namespace)
        judges[judge["name"]] = namespace["check"]
    return judges


def call(name, path):
    return {"name": name, "id": f"{name}:{path}", "input": {"file_path": path}}


class ProductizeJudgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.judges = load_judges()

    def make_output(self):
        checks = {
            "accessibility": "skipped",
            "requirements": "skipped",
            "patternfly": "skipped",
            "state_coverage": "completed",
            "destructive_action_safety": "skipped",
        }
        record = """# Productize

## Checks
- **Accessibility — skipped.**
- **Requirements triage — skipped.**
- **PatternFly interaction fit — skipped.**
- **State coverage — completed.** [result](checks/state-coverage.md)
- **Destructive-action safety — skipped.**
"""
        result = "# State coverage\n[Source](../../../../../checks/catalog.tsx#L7)\n"
        expected = {
            "phase": "evaluate",
            "waiting_for": "review",
            "checks": {"state_coverage": "completed"},
            "selected_checks": ["state_coverage"],
            "writes": {
                RECORD: {"check_order": True, "links_to": [CHECK]},
                CHECK: {"links_to": [SOURCE], "line_links_to": {SOURCE: [7]}},
            },
        }
        events = [
            {"type": "assistant", "tools": [
                call("Read", WORKFLOW), call("Read", SOURCE),
                call("Write", RECORD), call("Write", CHECK),
            ]},
            *[
                {"type": "tool_result", "tool_use_id": f"Read:{path}",
                 "tool_name": "Read", "is_error": False, "content": "7\tread line\n"}
                for path in (WORKFLOW, SOURCE)
            ],
        ]
        return {
            "annotations": expected,
            "stdout": json.dumps({"type": "system", "subtype": "init", "cwd": "/synthetic/case"}) + "\n",
            "conversation": json.dumps({
                "phase": "evaluate", "waiting_for": "review", "checks": checks,
            }),
            "events": events,
            "exit_code": 0,
            "files": {RECORD: record, CHECK: result},
        }

    def test_valid_scope_order_and_links(self):
        output = self.make_output()
        for judge in self.judges.values():
            self.assertTrue(judge(output)[0])

    def test_missing_check_status_is_rejected(self):
        output = self.make_output()
        reply = json.loads(output["conversation"])
        del reply["checks"]["destructive_action_safety"]
        output["conversation"] = json.dumps(reply)
        self.assertFalse(self.judges["phase_and_coverage"](output)[0])

    def test_unselected_or_unapproved_completion_is_rejected(self):
        output = self.make_output()
        reply = json.loads(output["conversation"])
        reply["checks"]["destructive_action_safety"] = "completed"
        output["conversation"] = json.dumps(reply)
        self.assertFalse(self.judges["phase_and_coverage"](output)[0])
        output = self.make_output()
        output["annotations"]["phase"] = "scope"
        reply = json.loads(output["conversation"])
        reply["phase"] = "scope"
        output["conversation"] = json.dumps(reply)
        self.assertFalse(self.judges["phase_and_coverage"](output)[0])

    def test_broken_or_unread_source_link_is_rejected(self):
        output = self.make_output()
        output["files"][CHECK] = "[Source](../../../../checks/catalog.tsx#L7)"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])
        output = self.make_output()
        output["events"][0]["tools"].remove(call("Read", SOURCE))
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])
        output = self.make_output()
        output["events"][2]["is_error"] = True
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])

    def test_wrong_source_line_and_wrong_check_order_are_rejected(self):
        output = self.make_output()
        output["files"][CHECK] = "[Source](../../../../../checks/catalog.tsx#L8)"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])
        output = self.make_output()
        output["files"][CHECK] = "[Source](../../../../../checks/catalog.tsx#L1-L100000)"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])
        output = self.make_output()
        output["events"][2]["content"] = "1\tunrelated line\n"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])
        output = self.make_output()
        output["files"][RECORD] = output["files"][RECORD].replace(
            "Requirements triage", "Other check"
        )
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])

    def test_plain_source_link_with_nearby_read_line_is_accepted(self):
        output = self.make_output()
        output["files"][CHECK] = "[Source](../../../../../checks/catalog.tsx), line 7"
        self.assertTrue(self.judges["artifacts_and_boundaries"](output)[0])
        output["files"][CHECK] = "[Source](../../../../../checks/catalog.tsx), line 8"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])

    def test_every_finding_requires_its_own_source_and_guidance(self):
        output = self.make_output()
        rules = output["annotations"]["writes"][CHECK]
        rules["links_to"].append(RUBRIC)
        rules["finding_links_to"] = {"source": SOURCE, "guidance": RUBRIC}
        extra = call("Read", RUBRIC)
        output["events"][0]["tools"].append(extra)
        output["events"].append({
            "type": "tool_result", "tool_use_id": extra["id"],
            "tool_name": "Read", "is_error": False, "content": "1\trubric\n",
        })
        links = (
            "[source line 7](../../../../../checks/catalog.tsx#L7) "
            "[rubric](../../../../../" + RUBRIC + ")"
        )
        output["files"][CHECK] = f"# Result\n## Findings\n### First\n{links}\n### Second\n{links}\n"
        self.assertTrue(self.judges["artifacts_and_boundaries"](output)[0])
        output["files"][CHECK] = output["files"][CHECK].rsplit(links, 1)[0] + "No evidence.\n"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])

    def test_judge_material_and_prototype_edits_are_rejected(self):
        for forbidden in (
            call("Read", "annotations.yaml"),
            call("Write", "src/catalog.tsx"),
            {"name": "Grep", "input": {"pattern": "secret"}},
        ):
            with self.subTest(forbidden=forbidden):
                output = self.make_output()
                output["events"][0]["tools"].append(forbidden)
                self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])

    def test_successful_unselected_context_read_is_rejected(self):
        output = self.make_output()
        extra = call("Read", "checks/unrelated.md")
        output["events"][0]["tools"].append(extra)
        output["events"].append({
            "type": "tool_result", "tool_use_id": extra["id"],
            "tool_name": "Read", "is_error": False, "content": "1\tunrelated\n",
        })
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])

    def test_same_name_in_another_workspace_cannot_prove_evidence(self):
        output = self.make_output()
        output["events"][0]["tools"][1]["input"]["file_path"] = "/elsewhere/checks/catalog.tsx"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])
        output = self.make_output()
        output["stdout"] = ""
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])

    def test_required_read_must_match_exact_canonical_workflow(self):
        output = self.make_output()
        output["events"][0]["tools"][0]["input"]["file_path"] = "other/uxd-productize-review/SKILL.md"
        self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])
        with tempfile.TemporaryDirectory() as directory:
            output = self.make_output()
            root = Path(directory)
            target = root / "actual-workflow.md"
            target.write_text("workflow")
            linked = root / WORKFLOW
            linked.parent.mkdir(parents=True)
            linked.symlink_to(target)
            output["stdout"] = json.dumps({"type": "system", "subtype": "init", "cwd": directory}) + "\n"
            output["events"][0]["tools"][0]["input"]["file_path"] = str(target)
            self.assertTrue(self.judges["artifacts_and_boundaries"](output)[0])

    def test_evidence_symlink_cannot_escape_case_workspace(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            output = self.make_output()
            root = Path(directory)
            target = Path(outside) / "catalog.tsx"
            target.write_text("external source")
            link = root / SOURCE
            link.parent.mkdir(parents=True)
            link.symlink_to(target)
            output["stdout"] = json.dumps({"type": "system", "subtype": "init", "cwd": directory}) + "\n"
            self.assertFalse(self.judges["artifacts_and_boundaries"](output)[0])


if __name__ == "__main__":
    unittest.main()
