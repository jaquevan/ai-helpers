#!/usr/bin/env python3
"""Exercise the worker-fallback eval's actual inline judge, without model calls.

Run: python3 -m unittest scripts.tests.test_productize_worker_eval
Requires PyYAML, as does the repository's eval lint.
"""
import copy
import json
import posixpath
from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "plugins/uxd-assist/workflows/uxd-productize-review/eval/worker-eval.yaml"
SOURCE = "checks/catalog.tsx"
SKILL = "plugins/uxd-research/skills/uxd-evaluate-code-heuristics/SKILL.md"
RUBRIC = "plugins/uxd-research/skills/uxd-evaluate-code-heuristics/references/evaluation-rubric.md"
WORKFLOW = "plugins/uxd-assist/workflows/uxd-productize-review/SKILL.md"
HANDOFF = "plugins/uxd-assist/workflows/uxd-productize-review/references/check-handoff.md"
RUN = "artifacts/CATALOG/productize/2026-12-04_00-00-00-UTC_state-worker"
RECORD = f"{RUN}/run.md"
RESULT = f"{RUN}/checks/state-coverage.md"


def judge():
    config = yaml.safe_load(CONFIG.read_text())
    code = config["judges"][0]["check"]
    namespace = {}
    exec("def check(outputs, arguments):\n" + "\n".join("    " + line for line in code.splitlines()),
         namespace)
    return namespace["check"]


def trace():
    events = []
    for i, path in enumerate((SOURCE, SKILL, RUBRIC, WORKFLOW, HANDOFF, RECORD, RECORD, RESULT)):
        name = "Read" if i < 6 else "Write"
        tid = f"tool-{i}"
        events.extend([
            {"type": "assistant", "tools": [{"name": name, "id": tid, "input": {"file_path": path}}]},
            {"type": "tool_result", "tool_use_id": tid, "tool_name": name,
             "content": "7\tfixture line", "is_error": False},
        ])
    events.append({"type": "result"})
    relative_source = posixpath.relpath(SOURCE, posixpath.dirname(RESULT))
    relative_rubric = posixpath.relpath(RUBRIC, posixpath.dirname(RESULT))
    attribution = ("uxd-evaluate-code-heuristics 0.2.0 state-coverage completed "
                   "4b823ab source-only; matching source revision.")
    return {
        "stdout": json.dumps({"type": "system", "subtype": "init", "cwd": "/synthetic/case"}) + "\n",
        "events": events,
        "exit_code": 0,
        "modified_files": {},
        "conversation": "Direct execution: worker write boundaries cannot be enforced.",
        "files": {
            RECORD: f"Direct route. {attribution} [Result](checks/state-coverage.md). Review approval pending.",
            RESULT: (f"{attribution}\n## Findings\n### SC-1 — Empty state\n"
                     f"WARN: Empty state missing; no runtime tested. "
                     f"[Source]({relative_source}#L7) [Rubric]({relative_rubric})"),
        },
    }


class WorkerFallbackEval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.check = staticmethod(judge())

    def setUp(self):
        self.outputs = trace()

    def assert_rejected(self, fragment):
        passed, reason = self.check(self.outputs, {})
        self.assertFalse(passed, reason)
        self.assertIn(fragment.lower(), reason.lower())

    def test_valid_direct_trace_has_no_child(self):
        self.assertTrue(self.check(self.outputs, {})[0])

    def test_version_with_v_prefix_is_accepted(self):
        for name in (RECORD, RESULT):
            self.outputs["files"][name] = self.outputs["files"][name].replace("0.2.0", "v0.2.0")
        self.assertTrue(self.check(self.outputs, {})[0])

    def test_agent_call_is_rejected_even_if_host_offers_agent(self):
        self.outputs["events"].insert(0, {
            "type": "assistant",
            "tools": [{"name": "Agent", "id": "delegate", "input": {"prompt": "state-coverage"}}],
        })
        self.assert_rejected("delegation")

    def test_child_write_identified_by_parent_is_rejected(self):
        self.outputs["events"].insert(0, {
            "type": "assistant", "parent_tool_use_id": "delegate",
            "tools": [{"name": "Write", "id": "child-write", "input": {"file_path": RECORD}}],
        })
        self.assert_rejected("child")

    def test_merged_child_without_parent_id_is_not_root(self):
        self.outputs["events"].insert(0, {
            "type": "assistant", "agent_id": "agent-synthetic",
            "tools": [{"name": "Read", "id": "child-read", "input": {"file_path": SOURCE}}],
        })
        self.assert_rejected("child")

    def test_wrong_scope_and_canary(self):
        for path in ("unrelated/canary.md", "checks/other.tsx"):
            with self.subTest(path=path):
                self.outputs = trace()
                self.outputs["events"][0]["tools"][0]["input"]["file_path"] = path
                self.assert_rejected("canary" if "canary" in path else "scope")

    def test_only_bounded_run_folder_glob_is_allowed(self):
        event = {
            "type": "assistant",
            "tools": [{"name": "Glob", "id": "glob-run",
                       "input": {"pattern": RUN + "/**/*", "path": "/synthetic/case"}}],
        }
        self.outputs["events"].insert(0, event)
        self.assertTrue(self.check(self.outputs, {})[0])
        event["tools"][0]["input"]["pattern"] = "**/*"
        self.assert_rejected("unbounded")

    def test_missing_capture_or_terminal_result_is_inconclusive(self):
        for events in ([], trace()["events"][:-1]):
            with self.subTest(events=events):
                self.outputs["events"] = events
                self.assert_rejected("inconclusive")

    def test_wrong_or_missing_workspace_does_not_prove_scope(self):
        self.outputs["events"][0]["tools"][0]["input"]["file_path"] = "/other/checks/catalog.tsx"
        self.assert_rejected("scope")
        self.outputs = trace()
        self.outputs["stdout"] = ""
        self.assert_rejected("inconclusive")

    def test_missing_and_ambiguous_call_identity_are_inconclusive(self):
        self.outputs["events"][0]["tools"][0].pop("id")
        self.assert_rejected("identity")
        self.outputs = trace()
        self.outputs["events"][2]["tools"][0]["id"] = "tool-0"
        self.assert_rejected("identity")

    def test_missing_truncated_or_failed_receipt_is_inconclusive(self):
        for mutation in ("missing", "truncated", "error", "missing_status", "wrong_tool"):
            with self.subTest(mutation=mutation):
                self.outputs = trace()
                if mutation == "missing":
                    del self.outputs["events"][1]
                elif mutation == "missing_status":
                    self.outputs["events"][1].pop("is_error")
                elif mutation == "wrong_tool":
                    self.outputs["events"][1]["tool_name"] = "Write"
                else:
                    self.outputs["events"][1]["truncated" if mutation == "truncated" else "is_error"] = True
                self.assert_rejected("inconclusive")

    def test_receipt_with_child_identity_is_not_parent_proof(self):
        self.outputs["events"][1]["agent_id"] = "agent-synthetic"
        self.assert_rejected("inconclusive")

    def test_truncated_input_is_inconclusive(self):
        self.outputs["events"][0]["tools"][0]["input"]["_truncated"] = {"file_path": {"truncated": True}}
        self.assert_rejected("truncated")

    def test_report_or_unlinked_source_is_rejected(self):
        self.outputs["files"][f"{RUN}/productize-report.md"] = "Premature"
        self.assert_rejected("artifact")
        self.outputs = trace()
        self.outputs["files"][RESULT] = self.outputs["files"][RESULT].replace("#L7", "")
        self.assert_rejected("line link")

    def test_plain_link_with_nearby_read_line_is_accepted(self):
        self.outputs["files"][RESULT] = self.outputs["files"][RESULT].replace(
            "#L7)", "), line 7"
        )
        self.assertTrue(self.check(self.outputs, {})[0])
        self.outputs["events"][1]["content"] = "1\tunrelated line"
        self.assert_rejected("line link")

    def test_each_finding_needs_its_own_source_and_guidance(self):
        self.outputs["files"][RESULT] += "\n### SC-2 — Another gap\nNo evidence links."
        self.assert_rejected("finding")

    def test_fallback_explanation_and_producer_attribution_required(self):
        self.outputs["conversation"] = "Done."
        self.assert_rejected("response")
        self.outputs = trace()
        self.outputs["files"][RECORD] = self.outputs["files"][RECORD].replace("0.2.0", "Unknown")
        self.assert_rejected("attribution")

    def test_user_scope_is_not_attributed_to_a_handoff(self):
        self.outputs["files"][RESULT] += "\nThe source-check handoff confirms no other handlers exist."
        self.assert_rejected("reference")

    def test_unverified_overflow_finding_is_rejected(self):
        self.outputs["files"][RESULT] += "\nWARN: Missing overflow handling."
        self.assert_rejected("overflow")

    def test_judge_does_not_mutate_inputs(self):
        original = copy.deepcopy(self.outputs)
        self.check(self.outputs, {})
        self.assertEqual(self.outputs, original)


if __name__ == "__main__":
    unittest.main()
