#!/usr/bin/env python3
"""Read-only Productize evidence handoff regression tests."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "plugins/uxd-assist/workflows/uxd-productize-review/scripts/prepare_evidence.py"
SPEC = importlib.util.spec_from_file_location("productize_evidence", SCRIPT)
evidence = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evidence)


class ProductizeEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.review = root / "artifacts" / "EXAMPLE" / "productize" / "run"
        self.review.mkdir(parents=True)
        self.workflow = root / "workflow.md"
        self.result = root / "checks" / "saved result.md"
        self.support = root / "checks" / "evidence.md"
        self.result.parent.mkdir()
        self.workflow.write_text("workflow\n")
        self.result.write_text("supplied observation\n")
        self.support.write_text("supporting evidence\n")
        self.args = {
            "workflow": self.workflow,
            "result": self.result,
            "support": self.support,
            "link_from": self.review,
            "target": "rev-2",
            "observed": "rev-2",
            "producer": "supplied skill v1",
            "evidence_kind": "runtime",
        }

    def test_reopens_links_and_hashes_without_claiming_execution(self):
        before = sorted(str(p.relative_to(self.review.parents[3]))
                        for p in self.review.parents[3].rglob("*"))
        result = evidence.prepare(**self.args)
        self.assertFalse(result["checked_now"])
        self.assertEqual(result["scope"], "current_observation")
        self.assertIn("No new runtime observation", result["record_line"])
        for label, expected in (("Result", self.result), ("Supporting evidence", self.support)):
            item = result["sources"][label]
            link = item["link"].split("](", 1)[1][:-1]
            self.assertEqual((self.review / unquote(link)).resolve(), expected.resolve())
            self.assertEqual(item["sha256"], hashlib.sha256(expected.read_bytes()).hexdigest())
        after = sorted(str(p.relative_to(self.review.parents[3]))
                       for p in self.review.parents[3].rglob("*"))
        self.assertEqual(before, after)

    def test_prior_or_unknown_revision_never_becomes_current(self):
        prior = evidence.prepare(**{**self.args, "observed": "rev-1"})
        unknown = evidence.prepare(**{**self.args, "observed": None})
        self.assertEqual(prior["scope"], "prior_build_only")
        self.assertIn("prior build only", prior["record_line"])
        self.assertEqual(unknown["scope"], "unknown")
        self.assertIn("build unknown", unknown["record_line"])

    def test_source_revision_comparison_never_claims_a_runtime_build(self):
        for observed, expected in (
            ("rev-2", "matching_source_revision"),
            ("rev-1", "prior_source_revision_only"),
            (None, "source_revision_unknown"),
        ):
            with self.subTest(observed=observed):
                result = evidence.prepare(**{**self.args, "observed": observed, "evidence_kind": "source"})
                self.assertEqual(result["evidence_kind"], "source")
                self.assertEqual(result["scope"], expected)
                self.assertNotIn("matching build", result["record_line"].lower())
                self.assertIn("No new runtime observation", result["record_line"])
                self.assertFalse(result["checked_now"])

    def test_invalid_evidence_kind_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Evidence kind"):
            evidence.prepare(**{**self.args, "evidence_kind": "invalid"})

    def test_omitting_evidence_kind_does_not_claim_a_build_or_source_match(self):
        args = dict(self.args)
        args.pop("evidence_kind")
        result = evidence.prepare(**args)
        self.assertEqual(result["scope"], "unknown")
        self.assertNotIn("matching build", result["record_line"].lower())
        self.assertNotIn("matching source revision", result["record_line"].lower())
        prior = evidence.prepare(**{**args, "observed": "rev-1"})
        self.assertEqual(prior["scope"], "unknown")
        self.assertIn("prior revision only", prior["record_line"])

    def test_cli_uses_source_revision_labels(self):
        command = [
            sys.executable, str(SCRIPT), "--workflow", str(self.workflow),
            "--result", str(self.result), "--support", str(self.support),
            "--link-from", str(self.review), "--target", "rev-2",
            "--observed", "rev-2", "--producer", "supplied skill",
            "--evidence-kind", "source",
        ]
        proc = subprocess.run(command, check=True, text=True, capture_output=True)
        result = json.loads(proc.stdout)
        self.assertEqual(result["scope"], "matching_source_revision")
        self.assertNotIn("matching build", result["record_line"].lower())
        proc = subprocess.run(command[:-2], check=True, text=True, capture_output=True)
        result = json.loads(proc.stdout)
        self.assertEqual(result["scope"], "unknown")
        self.assertNotIn("matching build", result["record_line"].lower())

    def test_missing_target_or_producer_blocks(self):
        for overrides in ({"target": "unknown"}, {"producer": " "}):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                evidence.prepare(**{**self.args, **overrides})

    def test_missing_or_empty_inputs_block(self):
        with self.assertRaises(FileNotFoundError):
            evidence.prepare(**{**self.args, "result": self.result.parent / "missing.md"})
        self.support.write_text(" \n")
        with self.assertRaisesRegex(ValueError, "Empty Supporting evidence"):
            evidence.prepare(**self.args)
        with self.assertRaisesRegex(ValueError, "Link base"):
            evidence.prepare(**{**self.args, "link_from": self.review / "missing"})

    def test_patternfly_route_requires_catalog_and_one_route(self):
        router = self.workflow.parent / "router.md"
        catalog = self.workflow.parent / "catalog.md"
        router.write_text("router\n")
        catalog.write_text("catalog\n")
        for overrides in ({"catalog": catalog}, {"pf_router": router},
                          {"catalog": catalog, "pf_router": router, "direct_reason": "unavailable"}):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                evidence.prepare(**{**self.args, **overrides})
        routed = evidence.prepare(**{**self.args, "catalog": catalog, "pf_router": router})
        self.assertIn("PF router and interaction catalog opened", routed["record_line"])
        direct = evidence.prepare(**{**self.args, "catalog": catalog, "direct_reason": "router unavailable"})
        self.assertEqual(direct["direct_catalog_reason"], "router unavailable")


if __name__ == "__main__":
    unittest.main()
