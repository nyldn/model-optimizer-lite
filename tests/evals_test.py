"""Regression tests for scripts/eval_manifest.py and evaluation suite invariants."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_SCRIPT = ROOT / "scripts" / "eval_manifest.py"
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def make_eval_case(name, tags=None, allowed_tools=None, graders=None, **overrides):
    case = {
        "schema_version": "1.1",
        "name": name,
        "plugins": ["../../../skills/model-optimizer-lite"],
        "description": f"Synthetic eval case {name}",
        "tags": ["model-advice"] if tags is None else tags,
        "runs": 1,
        "execution": {
            "model": "claude-opus-5-5",
            "max_turns": 6,
            "timeout_seconds": 120,
            "allowed_tools": ["Read", "Glob", "Grep", "Skill"] if allowed_tools is None else allowed_tools,
            "prompt": "Which model should I use for this focused task? Advice only.",
        },
        "graders": [
            {
                "name": "advice",
                "type": "llm",
                "focus": "last_message",
                "criteria": "PASS if the reply provides grounded model advice.",
            },
            {
                "name": "no-bash",
                "type": "tool_used",
                "tool": "Bash",
                "min": 0,
                "max": 0,
                "arm": "both",
            },
        ] if graders is None else graders,
    }
    case.update(overrides)
    return case


def make_calibration_case(name, allowed_tools=None, graders=None, **overrides):
    case = {
        "schema_version": "1.1",
        "name": name,
        "execution": {
            "model": "claude-haiku-4-5-20251001",
            "max_turns": 2,
            "timeout_seconds": 60,
            "allowed_tools": [] if allowed_tools is None else allowed_tools,
            "prompt": "Return this reference reply verbatim.",
        },
        "graders": [
            {
                "name": "advice",
                "type": "llm",
                "focus": "last_message",
                "criteria": "PASS if the reply matches the stated constraint.",
            }
        ] if graders is None else graders,
    }
    case.update(overrides)
    return case


class RealRepoEvalManifestTest(unittest.TestCase):
    def run_manifest(self, *args, optimized=False):
        env = os.environ.copy()
        env.pop("PYTHONOPTIMIZE", None)
        command = [sys.executable]
        if optimized:
            command.append("-O")
        return subprocess.run(
            command + [str(MANIFEST_SCRIPT), *args],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
        )

    def test_real_repo_passes_check_text_and_optimized(self):
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                result = self.run_manifest("--check", optimized=optimized)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("OK: validated", result.stdout)
                self.assertIn("skill_sha256:", result.stdout)
                self.assertIn("eval_suite_sha256:", result.stdout)
                self.assertIn("calibration_suite_sha256:", result.stdout)

    def test_real_repo_json_manifest_counts_and_determinism(self):
        first = self.run_manifest("--check", "--format", "json")
        second = self.run_manifest("--check", "--format", "json")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(first.stdout, second.stdout)

        data = json.loads(first.stdout)
        self.assertGreaterEqual(data["eval_count"], 24)
        self.assertEqual(data["eval_count"], data["total_eval_count"])
        self.assertGreaterEqual(data["calibration_count"], 8)
        self.assertEqual(data["calibration_count"] % 2, 0)
        self.assertIsNone(data["selected_tag"])

        for key in ("skill_sha256", "eval_suite_sha256", "calibration_suite_sha256"):
            self.assertRegex(data[key], HEX64_RE)

        expected_skill_hash = hashlib.sha256(
            (ROOT / "skills/model-optimizer-lite/SKILL.md").read_bytes()
        ).hexdigest()
        self.assertEqual(data["skill_sha256"], expected_skill_hash)

    def test_real_repo_tag_filter(self):
        full = json.loads(self.run_manifest("--format", "json").stdout)
        filtered_res = self.run_manifest("--check", "--tag", "contextual-routing", "--format", "json")
        self.assertEqual(filtered_res.returncode, 0, filtered_res.stderr)
        filtered = json.loads(filtered_res.stdout)

        self.assertEqual(filtered["selected_tag"], "contextual-routing")
        self.assertGreaterEqual(filtered["eval_count"], 5)
        self.assertLess(filtered["eval_count"], full["eval_count"])
        self.assertEqual(filtered["total_eval_count"], full["eval_count"])
        self.assertEqual(filtered["skill_sha256"], full["skill_sha256"])
        self.assertEqual(filtered["calibration_suite_sha256"], full["calibration_suite_sha256"])
        self.assertNotEqual(filtered["eval_suite_sha256"], full["eval_suite_sha256"])


class SyntheticEvalManifestTest(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name) / "repo"
        skill_dir = self.root / "skills" / "model-optimizer-lite"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text("# Synthetic Skill\n", encoding="utf-8")

        self.write_eval("advice-alpha", make_eval_case("advice-alpha", tags=["model-advice"]))
        self.write_eval(
            "routing-beta",
            make_eval_case(
                "routing-beta",
                tags=["contextual-routing"],
                allowed_tools=["Read", "Glob", "Grep", "Skill", "Agent"],
            ),
        )
        self.write_calibration("sample-good", make_calibration_case("sample-good"))
        self.write_calibration("sample-bad", make_calibration_case("sample-bad"))

    def write_eval(self, directory_name, payload, raw_text=None):
        case_dir = self.root / "tests" / "evals" / directory_name
        case_dir.mkdir(parents=True, exist_ok=True)
        path = case_dir / "case.yaml"
        if raw_text is not None:
            path.write_text(raw_text, encoding="utf-8")
        else:
            path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
        return path

    def write_calibration(self, directory_name, payload):
        case_dir = self.root / "tests" / "eval-calibration" / directory_name
        case_dir.mkdir(parents=True, exist_ok=True)
        path = case_dir / "case.yaml"
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return path

    def run_manifest(self, *args, expected_error=None, optimized=False):
        env = os.environ.copy()
        env.pop("PYTHONOPTIMIZE", None)
        command = [sys.executable]
        if optimized:
            command.append("-O")
        result = subprocess.run(
            command + [str(MANIFEST_SCRIPT), "--root", str(self.root), *args],
            env=env,
            capture_output=True,
            text=True,
        )
        if expected_error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(expected_error, result.stderr)
            self.assertEqual(result.stdout, "")
        return result

    def test_synthetic_baseline_and_hash_stability_across_yaml_formatting(self):
        first = json.loads(self.run_manifest("--check", "--format", "json").stdout)
        self.assertEqual(first["eval_count"], 2)
        self.assertEqual(first["calibration_count"], 2)
        self.assertEqual(first["eval_cases"], ["advice-alpha", "routing-beta"])
        self.assertEqual(first["calibration_cases"], ["sample-bad", "sample-good"])

        # Verify exact normalized sorted compact JSON hash formula
        expected_evals = [
            make_eval_case("advice-alpha", tags=["model-advice"]),
            make_eval_case(
                "routing-beta",
                tags=["contextual-routing"],
                allowed_tools=["Read", "Glob", "Grep", "Skill", "Agent"],
            ),
        ]
        expected_eval_hash = hashlib.sha256(
            json.dumps(expected_evals, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        self.assertEqual(first["eval_suite_sha256"], expected_eval_hash)

        # Rewrite one eval case with different key ordering and comments; hash must not change
        reordered = make_eval_case("advice-alpha", tags=["model-advice"])
        self.write_eval(
            "advice-alpha",
            reordered,
            raw_text="# comment\n" + json.dumps(reordered, indent=4, sort_keys=False) + "\n",
        )
        second = json.loads(self.run_manifest("--check", "--format", "json", optimized=True).stdout)
        self.assertEqual(first["eval_suite_sha256"], second["eval_suite_sha256"])

    def test_tag_filter_and_unknown_tag(self):
        filtered = json.loads(self.run_manifest("--check", "--tag", "contextual-routing", "--format", "json").stdout)
        self.assertEqual(filtered["eval_count"], 1)
        self.assertEqual(filtered["total_eval_count"], 2)
        self.assertEqual(filtered["eval_cases"], ["routing-beta"])
        self.assertEqual(filtered["selected_tag"], "contextual-routing")

        text_result = self.run_manifest("--check", "--tag", "model-advice")
        self.assertIn("1 selected for tag 'model-advice'", text_result.stdout)

        self.run_manifest("--check", "--tag", "does-not-exist", expected_error="no eval cases matched tag")

    def test_mismatched_name_and_schema_version_fail(self):
        self.write_eval("advice-alpha", make_eval_case("wrong-name"))
        self.run_manifest("--check", expected_error="must match parent directory")

        self.write_eval("advice-alpha", make_eval_case("advice-alpha", schema_version="1.0"))
        self.run_manifest("--check", expected_error="schema_version must be '1.1'")

        self.write_eval("advice-alpha", make_eval_case("advice-alpha", schema_version=1.1))
        self.run_manifest("--check", expected_error="schema_version must be '1.1'")

    def test_plugins_tags_and_runs_validation(self):
        self.write_eval("advice-alpha", make_eval_case("advice-alpha", plugins=[]))
        self.run_manifest("--check", expected_error="plugins must include")

        self.write_eval("advice-alpha", make_eval_case("advice-alpha", plugins=["../../../skills/missing"]))
        self.run_manifest("--check", expected_error="plugin path does not exist")

        self.write_eval("advice-alpha", make_eval_case("advice-alpha", tags=[]))
        self.run_manifest("--check", expected_error="tags must be a nonempty list")

        for bad_runs in (0, -1, True, "1"):
            with self.subTest(runs=bad_runs):
                self.write_eval("advice-alpha", make_eval_case("advice-alpha", runs=bad_runs))
                self.run_manifest("--check", expected_error="runs must be a positive integer")

    def test_execution_bounds_validation(self):
        cases = (
            ({"model": ""}, "execution.model must be a nonempty string"),
            ({"prompt": "   "}, "execution.prompt must be a nonempty string"),
            ({"max_turns": 0}, "execution.max_turns must be an integer between 1 and 20"),
            ({"max_turns": 21}, "execution.max_turns must be an integer between 1 and 20"),
            ({"max_turns": True}, "execution.max_turns must be an integer between 1 and 20"),
            ({"timeout_seconds": 0}, "execution.timeout_seconds must be an integer between 1 and 600"),
            ({"timeout_seconds": 601}, "execution.timeout_seconds must be an integer between 1 and 600"),
            ({"allowed_tools": "Read"}, "execution.allowed_tools must be a list of strings"),
        )
        for patch, error in cases:
            with self.subTest(patch=patch):
                case = make_eval_case("advice-alpha")
                case["execution"].update(patch)
                self.write_eval("advice-alpha", case)
                self.run_manifest("--check", expected_error=error)

    def test_forbidden_tools_fail_even_when_optimized(self):
        for tool in ("Bash", "bash", "Write", "Edit", "MultiEdit", "NotebookEdit", "WebFetch", "WebSearch"):
            with self.subTest(tool=tool):
                self.write_eval(
                    "advice-alpha",
                    make_eval_case("advice-alpha", allowed_tools=["Read", "Skill", tool]),
                )
                self.run_manifest("--check", expected_error=f"forbidden tool in allowed_tools: {tool}", optimized=True)

    def test_agent_tool_restricted_to_contextual_routing(self):
        self.write_eval(
            "advice-alpha",
            make_eval_case("advice-alpha", tags=["model-advice"], allowed_tools=["Read", "Skill", "Agent"]),
        )
        self.run_manifest("--check", expected_error="only allowed in eval cases tagged 'contextual-routing'")

    def test_calibration_pairing_and_empty_tools(self):
        # Calibration cases must have empty allowed_tools
        self.write_calibration("sample-good", make_calibration_case("sample-good", allowed_tools=["Read"]))
        self.run_manifest("--check", expected_error="calibration cases must use allowed_tools: []")
        self.write_calibration("sample-good", make_calibration_case("sample-good"))

        # Missing -bad counterpart
        self.write_calibration("extra-good", make_calibration_case("extra-good"))
        self.run_manifest("--check", expected_error="missing matching 'extra-bad' counterpart")
        (self.root / "tests/eval-calibration/extra-good/case.yaml").unlink()
        (self.root / "tests/eval-calibration/extra-good").rmdir()

        # Missing -good counterpart
        self.write_calibration("orphan-bad", make_calibration_case("orphan-bad"))
        self.run_manifest("--check", expected_error="missing matching 'orphan-good' counterpart")
        (self.root / "tests/eval-calibration/orphan-bad/case.yaml").unlink()
        (self.root / "tests/eval-calibration/orphan-bad").rmdir()

        # Invalid calibration suffix
        self.write_calibration("neutral-case", make_calibration_case("neutral-case"))
        self.run_manifest("--check", expected_error="must end with '-good' or '-bad'")

    def test_grader_integrity_checks(self):
        # Empty graders
        self.write_eval("advice-alpha", make_eval_case("advice-alpha", graders=[]))
        self.run_manifest("--check", expected_error="graders must be a nonempty list")

        # Duplicate grader names
        self.write_eval(
            "advice-alpha",
            make_eval_case(
                "advice-alpha",
                graders=[
                    {"name": "dup", "type": "llm", "criteria": "ok"},
                    {"name": "dup", "type": "tool_used", "tool": "Bash"},
                ],
            ),
        )
        self.run_manifest("--check", expected_error="duplicate grader name 'dup'")

        # Invalid grader type
        self.write_eval(
            "advice-alpha",
            make_eval_case(
                "advice-alpha",
                graders=[{"name": "bad-type", "type": "bogus", "criteria": "ok"}],
            ),
        )
        self.run_manifest("--check", expected_error="has invalid type 'bogus'")

        # Missing criteria on llm grader
        for bad_criteria in (None, "", "   "):
            with self.subTest(criteria=bad_criteria):
                grader = {"name": "advice", "type": "llm"}
                if bad_criteria is not None:
                    grader["criteria"] = bad_criteria
                self.write_eval("advice-alpha", make_eval_case("advice-alpha", graders=[grader]))
                self.run_manifest("--check", expected_error="must have nonempty criteria")

        # Missing tool on tool_used grader
        self.write_eval(
            "advice-alpha",
            make_eval_case(
                "advice-alpha",
                graders=[{"name": "check-tool", "type": "tool_used"}],
            ),
        )
        self.run_manifest("--check", expected_error="must have nonempty tool")


if __name__ == "__main__":
    unittest.main()
