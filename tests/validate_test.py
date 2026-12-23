"""Regression tests for the public validator contract using isolated repositories."""

import json
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ValidatorTest(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name) / "repo"
        self.root.mkdir()
        shutil.copytree(ROOT / "skills", self.root / "skills")
        shutil.copytree(ROOT / "scripts", self.root / "scripts")
        shutil.copy2(ROOT / ".gitignore", self.root / ".gitignore")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.skill_dir = self.root / "skills/model-optimizer-lite"
        self.skill = self.skill_dir / "SKILL.md"
        self.ui = self.skill_dir / "agents/openai.yaml"

    def run_validator(self, expected_error=None, optimized=False, extra_args=(), cwd=None):
        env = os.environ.copy()
        env.pop("PYTHONOPTIMIZE", None)
        command = [sys.executable]
        if optimized:
            command.append("-O")
        result = subprocess.run(
            command + ["scripts/validate.py", *extra_args],
            cwd=self.root if cwd is None else cwd,
            env=env,
            capture_output=True,
            text=True,
        )
        if expected_error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("OK:", result.stdout)
        else:
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(expected_error, result.stderr)
            self.assertNotIn("OK:", result.stdout)

    def test_current_package_passes(self):
        self.run_validator()
        self.run_validator(optimized=True)

    def test_real_repository_passes(self):
        self.run_validator(cwd=ROOT)
        self.run_validator(optimized=True, cwd=ROOT)

    def test_frontmatter_requires_valid_yaml_and_types(self):
        original = self.skill.read_text()
        for description, error in (
            ('"unterminated', "invalid YAML"),
            ("[]", "description must be a nonempty string"),
            ('""', "description must be a nonempty string"),
            ("null", "description must be a nonempty string"),
        ):
            with self.subTest(description=description):
                lines = original.splitlines()
                lines[2] = "description: " + description
                self.skill.write_text("\n".join(lines) + "\n")
                self.run_validator(error)

    def test_yaml_must_be_a_mapping(self):
        self.skill.write_text("---\n- name: model-optimizer-lite\n---\nInstructions\n")
        self.run_validator("frontmatter must be a YAML mapping")

    def test_metadata_must_be_a_mapping(self):
        self.skill.write_text(self.skill.read_text().replace("metadata:", "other:", 1))
        self.run_validator("skill metadata must be a mapping")

    def write_instructions(self, instructions):
        header, separator, _ = self.skill.read_text().partition("\n---\n")
        self.assertTrue(separator)
        self.skill.write_text(header + separator + instructions + "\n")

    def test_empty_instructions_fail(self):
        self.write_instructions("")
        self.run_validator("instructions must not be empty")

    def test_frontmatter_cannot_unconditionally_override_runtime(self):
        original = self.skill.read_text()
        for field, value in (
            ("model", "opus"), ("effort", "max"), ("context", "fork"),
            ("agent", "Explore"), ("hooks", "{}"), ("allowed-tools", "Bash"),
            ("disallowed-tools", "Bash"),
        ):
            with self.subTest(field=field):
                self.skill.write_text(original.replace("name: model-optimizer-lite\n", f"name: model-optimizer-lite\n{field}: {value}\n", 1))
                self.run_validator("skill frontmatter cannot set unconditional runtime overrides")

    def test_ui_requires_parsed_fields(self):
        original = self.ui.read_text()
        for value, error in (
            ("\n".join("# " + line for line in original.splitlines()), "must be a YAML mapping"),
            (original + 'broken: "unterminated\n', "invalid YAML"),
            (original.replace("interface:", "appearance:", 1), "interface must be a mapping"),
            (original.replace('default_prompt: "', 'unused: "', 1), "default_prompt must invoke"),
            (original + "  default_prompt: []\n", "default_prompt must invoke"),
        ):
            with self.subTest(error=error):
                self.ui.write_text(value + "\n")
                self.run_validator(error)

    def test_file_symlinks_fail(self):
        external = self.root.parent / "external-skill.md"
        shutil.copy2(self.skill, external)
        self.skill.unlink()
        for target in (external, self.root.parent / "missing.md"):
            with self.subTest(target=target.name):
                self.skill.symlink_to(target)
                self.run_validator("symlink not allowed")
                self.skill.unlink()

    def test_directory_symlinks_fail(self):
        for path in (self.skill_dir / "agents", self.skill_dir, self.root / "skills"):
            with self.subTest(path=path.name):
                external = self.root.parent / "external-directory"
                path.rename(external)
                path.symlink_to(external, target_is_directory=True)
                self.run_validator("symlink not allowed")
                path.unlink()
                external.rename(path)

    def test_unexpected_files_fail_even_when_optimized(self):
        (self.skill_dir / "helper.py").write_text('print("unexpected executable")\n')
        self.run_validator("unexpected installed files")
        self.run_validator("unexpected installed files", optimized=True)

    def test_missing_required_file_fails(self):
        self.ui.unlink()
        self.run_validator("unexpected installed files")

    def test_instruction_references_fail_even_when_optimized(self):
        self.write_instructions("Read scripts/helper.py.")
        self.run_validator("must be self-contained", optimized=True)

    def test_blocked_tracked_files_fail_even_when_optimized(self):
        for relative in (".env", "research/private.md", ".claude/settings.json"):
            with self.subTest(path=relative):
                path = self.root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("test fixture, no private data\n")
                subprocess.run(["git", "add", "-f", relative], cwd=self.root, check=True)
                self.run_validator("blocked file present", optimized=True)
                subprocess.run(["git", "rm", "-f", "--cached", relative], cwd=self.root, check=True, capture_output=True)
                path.unlink()

    def test_version_requires_valid_semver_and_expected_release(self):
        original = self.skill.read_text()
        for bad_version, error in (
            ('"6.0"', "skill version must be valid SemVer"),
            ('"v6.2.2"', "skill version must be valid SemVer"),
            ('"latest"', "skill version must be valid SemVer"),
            ('"6.2.3"', "unexpected skill version"),
        ):
            with self.subTest(version=bad_version):
                self.skill.write_text(original.replace('version: "6.2.2"', f"version: {bad_version}", 1))
                self.run_validator(error)

    def test_description_length_newlines_and_angle_brackets(self):
        original = self.skill.read_text()
        lines = original.splitlines()

        # Exceeds 1024 characters
        too_long = list(lines)
        too_long[2] = 'description: "' + ("a" * 1025) + '"'
        self.skill.write_text("\n".join(too_long) + "\n")
        self.run_validator("at most 1024 characters", optimized=True)

        # Raw newline via YAML block scalar and double-quoted escape
        for label, replacement in (
            ("block-scalar", "description: |\n  Line one.\n  Line two."),
            ("quoted-newline", 'description: "Line one\\nLine two"'),
        ):
            with self.subTest(case=label):
                updated = list(lines)
                updated[2] = replacement
                self.skill.write_text("\n".join(updated) + "\n")
                self.run_validator("description must be single-line")

        # Angle brackets in description
        for label, value in (
            ("open-tag", '"Use <model> selection."'),
            ("close-tag", '"Choose model > effort."'),
            ("html-tag", '"Choose <b>model</b>."'),
        ):
            with self.subTest(case=label):
                updated = list(lines)
                updated[2] = "description: " + value
                self.skill.write_text("\n".join(updated) + "\n")
                self.run_validator("description must not contain angle brackets")

    def test_skill_rejects_local_paths_and_file_links(self):
        for sample in (
            "Read /home/alice/x for notes.",
            "Read /Users/bob/x for notes.",
            "Open file:///tmp/x for notes.",
            r"Open C:\Users\bob\x for notes.",
        ):
            with self.subTest(sample=sample):
                self.write_instructions(sample)
                self.run_validator("local absolute paths or file:// links", optimized=True)

        # External URLs containing /home/ should remain valid.
        self.write_instructions("See https://example.com/home/guide for public docs.")
        self.run_validator()

    def test_private_path_leaks_fail_in_public_docs_even_when_optimized(self):
        readme = self.root / "README.md"
        for leak in ("/home/alice/x", "/Users/bob/x", "file:///tmp/x"):
            with self.subTest(leak=leak):
                readme.write_text(f"# Notes\n\nLocal path: {leak}\n")
                self.run_validator("private path leak", optimized=True)
                self.run_validator(extra_args=("--package-only",))

        # Clean README passes, and gitignored local eval results do not trigger failure.
        readme.write_text("# Notes\n\nPublic docs only.\n")
        ignored = self.root / "tests/evals/results/trace.json"
        ignored.parent.mkdir(parents=True, exist_ok=True)
        ignored.write_text('{"cwd": "/home/alice/x"}\n')
        self.run_validator(optimized=True)

    def test_catalog_date_consistency(self):
        reviewed_on = json.loads((ROOT / "docs/catalog-snapshot.json").read_text())["reviewed_on"]
        snapshot = self.root / "docs/catalog-snapshot.json"
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        snapshot.write_text(json.dumps({"schema_version": 1, "reviewed_on": reviewed_on}) + "\n")
        self.run_validator(optimized=True)

        snapshot.write_text(json.dumps({"schema_version": 1, "reviewed_on": "1999-01-01"}) + "\n")
        self.run_validator("catalog date mismatch", optimized=True)

        snapshot.write_text(json.dumps({"schema_version": 1, "reviewed_on": "December 18"}) + "\n")
        self.run_validator("reviewed_on must be YYYY-MM-DD")

        snapshot.write_text("{not valid json\n")
        self.run_validator("invalid JSON")

    def test_markdown_links_and_heading_anchors(self):
        docs = self.root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        (docs / "guide.md").write_text(
            "# Guide\n\n"
            "## Overview & Setup\n\n"
            "## allowed_tools\n\n"
            "## `__init__` and _emphasis_\n\n"
            "Setext One\n===\n\n"
            "Setext Two\n---\n\n"
            "Plain paragraph\n\n---\n\n"
            "- List item\n---\n\n"
            "## Notes\n\n"
            "## Notes\n\n"
            "```markdown\n"
            "# Ignored Heading\n"
            "[Fake broken link](does-not-exist.md#nope)\n"
            "```\n"
        )
        readme = self.root / "README.md"
        valid_readme = (
            "# Main Title\n\n"
            "[![Badge](https://example.com/badge.svg)](docs/guide.md)\n"
            "[`guide.md`](docs/guide.md)\n"
            "[Jump local](#section-one)\n"
            "[Overview](docs/guide.md#overview--setup)\n"
            "[Underscore](docs/guide.md#allowed_tools)\n"
            "[Setext](docs/guide.md#setext-one) and [another](docs/guide.md#setext-two)\n"
            "[Code and emphasis](docs/guide.md#__init__-and-emphasis)\n"
            "[Second notes](docs/guide.md#notes-1)\n"
            "[External](https://example.com/missing#nope)\n"
            "[Mail](mailto:test@example.com)\n"
            "Inline code `[broken](missing.md#nope)` is ignored.\n\n"
            "```sh\n"
            "echo '[broken](missing.md)'\n"
            "```\n\n"
            "## Section One\n"
        )
        readme.write_text(valid_readme)
        self.run_validator()
        self.run_validator(optimized=True)

        # Broken local file link
        readme.write_text(valid_readme + "\n[Missing](docs/missing.md)\n")
        self.run_validator("broken local markdown link", optimized=True)

        # Broken same-file heading anchor
        readme.write_text(valid_readme + "\n[Bad local](#no-such-heading)\n")
        self.run_validator("broken markdown anchor")

        # Broken cross-file heading anchor (including heading only inside fenced block)
        for bad_anchor in ("#missing-section", "#ignored-heading", "#overview-setup", "#allowedtools", "#plain-paragraph", "#list-item"):
            with self.subTest(anchor=bad_anchor):
                readme.write_text(valid_readme + f"\n[Bad target](docs/guide.md{bad_anchor})\n")
                self.run_validator("broken markdown anchor", optimized=True)

        # Link escaping repository root
        readme.write_text(valid_readme + "\n[Escape](../outside.md)\n")
        self.run_validator("escapes repository")


if __name__ == "__main__":
    unittest.main()
