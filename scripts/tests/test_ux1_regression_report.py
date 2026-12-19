"""Exercise the local UX runner with synthetic process results only."""

from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "ux1_suite", Path(__file__).resolve().parents[1] / "ux1_acceptance_suite.py"
)
suite = importlib.util.module_from_spec(spec)
spec.loader.exec_module(suite)


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.report = Path(tmp.name) / "nested" / "report.json"
        self.args = SimpleNamespace(
            report=str(self.report), base_url="http://127.0.0.1:5173",
            workspace_id="00000000-0000-4000-8000-000000000001",
            chrome="chrome", with_build=True, only=None, with_performance=False,
            capture_review=False, expected_web_revision=None, timeout=1, fail_fast=True,
        )
        self.ok = subprocess.CompletedProcess([], 0, "", "")

    def invoke(self, effect):
        with patch.object(suite.subprocess, "run", side_effect=effect), redirect_stdout(io.StringIO()):
            code = suite.run(self.args)
        return code, json.loads(self.report.read_text())

    def test_fail_fast_keeps_all_planned_rows(self):
        self.args.capture_review = True
        code, report = self.invoke([self.ok, subprocess.CompletedProcess([], 1, "", "error")])
        self.assertEqual((code, report["status"]), (1, "FAIL"))
        self.assertEqual(report["counts"]["NOT_RUN"], len(suite.CASES) + 1)
        self.assertEqual(report["counts"]["PASS"], 1)
        self.assertEqual(report["counts"]["FAIL"], 1)
        self.assertIn("finished_at", report)

    def test_timeout_and_missing_command_are_distinct(self):
        self.args.fail_fast = False
        self.args.only = ["catalog"]
        code, report = self.invoke([FileNotFoundError(2, "not found"),
                                    subprocess.TimeoutExpired("npm", 1), self.ok])
        self.assertEqual(code, 1)
        self.assertEqual([r["status"] for r in report["cases"]], ["ERROR", "TIMEOUT", "PASS"])

    def test_partial_selection_distinguishes_omissions(self):
        self.args.only = ["catalog"]
        self.args.with_build = False
        code, report = self.invoke([self.ok])
        self.assertEqual((code, report["status"]), (0, "PARTIAL"))
        self.assertEqual(len(report["omitted_cases"]), len(suite.CASES) - 1)
        self.assertEqual(report["counts"]["NOT_RUN"], 0)

    def test_interruption_preserves_last_snapshot(self):
        with self.assertRaises(KeyboardInterrupt):
            self.invoke([KeyboardInterrupt()])
        report = json.loads(self.report.read_text())
        self.assertEqual(report["status"], "RUNNING")
        self.assertEqual(report["counts"]["RUNNING"], 1)
        self.assertEqual(report["counts"]["NOT_RUN"], len(suite.CASES) + 1)

    def test_complete_fixture_run_never_claims_visual_or_provider_acceptance(self):
        code, report = self.invoke(lambda *a, **kw: self.ok)
        self.assertEqual((code, report["status"]), (0, "PASS"))
        self.assertEqual(report["counts"]["PASS"], len(suite.CASES) + 2)
        self.assertEqual(report["human_visual_acceptance"], "NOT_RUN")
        self.assertEqual(report["provider_acceptance"], "NOT_RUN")

    def test_nonlocal_target_rejected_before_launch(self):
        self.args.base_url = "https://example.org"
        with self.assertRaises(ValueError):
            self.invoke([])
        self.assertFalse(self.report.exists())
