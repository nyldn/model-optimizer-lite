"""Drift, failure, and read-only contracts using synthetic public documents."""

from contextlib import redirect_stdout, redirect_stderr
from http.client import IncompleteRead
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import URLError
from urllib.request import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_catalog as catalog


class CatalogTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.sources = {}
        for key, (url, kind, sentinel) in catalog.SOURCES.items():
            text = f"{sentinel}\n\nThe model gpt-6.1-sol supports reasoning effort high. Model access depends on the account and client.\n\nMinimum version 2.1.284.\n"
            if kind == "html":
                text = "<main>" + "".join(f"<p>{line}</p>" for line in text.splitlines() if line) + "</main>"
            self.source_path(key).write_text(text)
            self.sources[key] = {"url": url, **catalog.fingerprint(key, text)}
        self.baseline = self.root / "baseline.json"
        self.baseline.write_text(json.dumps({"schema_version": 1, "reviewed_on": "2026-10-06", "sources": self.sources}))
        self.original = self.baseline.read_bytes()

    def source_path(self, key):
        kind = catalog.SOURCES[key][1]
        return self.root / (key + (".md" if kind == "markdown" else ".html"))

    def run_check(self, *args):
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            code = catalog.main(["--baseline", str(self.baseline), "--source-dir", str(self.root), *args])
        self.assertEqual(self.baseline.read_bytes(), self.original)
        return code, output.getvalue(), errors.getvalue()

    def test_unchanged_and_source_linked_report(self):
        code, report, error = self.run_check()
        self.assertEqual(code, 0, error)
        for url, _, _ in catalog.SOURCES.values():
            self.assertIn(url, report)
        self.assertEqual(report.count(": unchanged."), len(catalog.SOURCES))

    def test_model_addition_and_removal_are_mentions(self):
        path = self.source_path("openai-client")
        path.write_text(path.read_text().replace("gpt-6.1-sol", "gpt-7-sol"))
        code, output, _ = self.run_check("--format", "json")
        self.assertEqual(code, 1)
        finding = json.loads(output)["sources"][0]
        self.assertEqual(finding["added_mentions"], ["gpt-7-sol"])
        self.assertEqual(finding["removed_mentions"], ["gpt-6.1-sol"])

    def test_guidance_changes_without_new_model(self):
        path = self.source_path("claude-config")
        path.write_text(path.read_text().replace("effort high", "effort medium").replace("2.1.284", "2.1.300"))
        code, output, _ = self.run_check("--format", "json")
        self.assertEqual(code, 1)
        finding = next(item for item in json.loads(output)["sources"] if item["source"] == "claude-config")
        self.assertEqual(finding["added_mentions"], [])
        self.assertEqual(finding["changed_categories"], ["effort", "client-requirements"])

    def test_other_documentation_changes_still_require_review(self):
        path = self.source_path("openai-client")
        path.write_text(path.read_text() + "\n\nThe desktop application now includes a new composer control.\n")
        code, output, _ = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("Other documentation text changed", output)

    def test_html_layout_navigation_scripts_do_not_change_fingerprint(self):
        path = self.source_path("claude-config")
        before = catalog.fingerprint("claude-config", path.read_text())
        changed = '<nav>gpt-9-sol effort max</nav><script>fetch("private")</script>' + path.read_text().replace("<main>", '<main class="new"><nav>Deprecated gpt-9-sol</nav><script>gpt-9-sol</script>')
        changed = changed.replace("model gpt-6.1-sol", "model <code>gpt-6.1-sol</code>")
        self.assertEqual(before, catalog.fingerprint("claude-config", changed))

    def test_openai_release_notes_ignore_page_age_but_report_a_retirement(self):
        path = self.source_path("openai-release")
        page = path.read_text().replace("<p>Minimum", "<div>Updated: 17 hours ago</div><p>Minimum")
        for age in ("17 hours ago", "yesterday", "13 days ago", "last month"):
            path.write_text(page.replace("17 hours ago", age))
            self.assertEqual(self.run_check()[0], 0, age)

        for notice in ("We’ve retired GPT-5.6 Sol in Chat.", "Updated: GPT-5.6 Sol is retired"):
            path.write_text(page.replace("</main>", f"<p>{notice}</p></main>"))
            code, output, _ = self.run_check("--format", "json")
            self.assertEqual(code, 1, notice)
            finding = next(item for item in json.loads(output)["sources"] if item["source"] == "openai-release")
            self.assertIn("gpt-5.6-sol", finding["added_mentions"])
            self.assertEqual(finding["changed_categories"], ["retirements"])

    def test_markdown_wrapping_and_model_links(self):
        text = self.source_path("openai-client").read_text()
        self.assertEqual(catalog.fingerprint("openai-client", text), catalog.fingerprint("openai-client", text.replace("supports reasoning", "supports\nreasoning")))
        text += '\n\n[GPT-6 Astra](/api/docs/models/gpt-6-astra.md)\n<img src="gpt-8-wallpaper.webp">\n'
        mentions = catalog.fingerprint("openai-client", text)["model_mentions"]
        self.assertIn("gpt-6-astra", mentions)
        self.assertFalse(any("wallpaper" in item or item.endswith(".md") for item in mentions))

    def test_markdown_heredoc_preserves_later_model_entries(self):
        text = self.source_path("claude-changelog").read_text()
        text += '\n\n- Fixed `cat > file <<EOF` display\n- Added Claude Fable 5.2 (`claude-fable-5-2`)\n- Added `--settings <file>`\n'
        mentions = catalog.fingerprint("claude-changelog", text)["model_mentions"]
        self.assertIn("claude-fable-5-2", mentions)

    def test_terra_display_name_is_detected_without_a_model_id(self):
        text = self.source_path("openai-client").read_text()
        text += "\n\nCodex removed GPT-5.6 Terra from the model picker.\n"
        mentions = catalog.fingerprint("openai-client", text)["model_mentions"]
        self.assertIn("gpt-5.6-terra", mentions)

    def test_multiline_markdown_components_do_not_add_models(self):
        text = self.source_path("openai-client").read_text()
        component = '\n\n<ModelDetails\n  name="gpt-9-sol"\n  wallpaperUrl="/images/gpt-9-sol-texture.webp"\n/>\n'
        self.assertEqual(catalog.fingerprint("openai-client", text), catalog.fingerprint("openai-client", text + component))

    def test_client_model_card_keeps_slug_when_prose_mention_is_removed(self):
        path = self.source_path("openai-client")
        card = """
<ModelDetails
  name="Earlier Sol model"
  slug="gpt-6.1-sol"
  wallpaperUrl="/images/gpt-9-sol-texture.webp"
/>
"""
        path.write_text(path.read_text().replace("gpt-6.1-sol", "an earlier model") + card)
        code, output, error = self.run_check("--format", "json")
        self.assertEqual(code, 1, error)
        finding = json.loads(output)["sources"][0]
        self.assertEqual(finding["removed_mentions"], [])
        self.assertEqual(finding["added_mentions"], [])

    def test_adjacent_table_cells_keep_model_ids_separate(self):
        text = self.source_path("claude-models").read_text().replace("</main>", "<table><tr><td>claude-opus-5-5</td><td>claude-sonnet-5-5</td></tr></table></main>")
        mentions = catalog.fingerprint("claude-models", text)["model_mentions"]
        self.assertIn("claude-opus-5-5", mentions)
        self.assertIn("claude-sonnet-5-5", mentions)

    def test_claude_overview_accepts_current_and_previous_layouts(self):
        models = ["claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
        row = "<tr><th>Claude API ID</th>" + "".join(f"<td>{model}</td>" for model in models) + "</tr>"
        for heading in ("Compare models", "Latest models"):
            with self.subTest(heading=heading):
                text = f"<main><h1>Models overview</h1><h2>{heading}</h2><table>{row}</table></main>"
                self.assertEqual(catalog.fingerprint("claude-models", text)["model_mentions"], sorted(models))

    def test_claude_overview_requires_catalog_content(self):
        padding = "Documentation is temporarily unavailable. " * 4
        for text in (
            f"<main><h1>Models overview</h1><p>claude-opus-5-5 {padding}</p></main>",
            f"<nav>Claude API ID</nav><main><p>claude-opus-5-5 {padding}</p></main>",
            f"<main><h1>Models overview</h1><p>Claude API ID {padding}</p></main>",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                catalog.fingerprint("claude-models", text)

    def test_repository_snapshot_matches_current_schema(self):
        self.assertEqual(len(catalog.load_baseline(catalog.BASELINE)["sources"]), 8)

    def test_error_page_and_missing_html_main_fail_closed(self):
        for text in ("<main>Access denied</main>", "<article>Model aliases gpt-6-sol effort high</article>"):
            self.source_path("claude-config").write_text(text)
            code, output, _ = self.run_check("--format", "json")
            self.assertEqual(code, 2)
            finding = next(item for item in json.loads(output)["sources"] if item["source"] == "claude-config")
            self.assertEqual(finding["status"], "error")

    def test_network_failure_does_not_claim_unchanged(self):
        with patch.object(catalog, "read_source", side_effect=URLError("unavailable")):
            report, sources = catalog.compare(catalog.load_baseline(self.baseline))
        self.assertEqual(report["exit_code"], 2)
        self.assertEqual(sources, {})
        self.assertTrue(all(item["status"] == "error" for item in report["sources"]))

    def test_malformed_baseline_is_a_clean_error(self):
        for value in ("{", "[]", '{"schema_version":99}', self.original.decode().replace('"reviewed_on": "2026-10-06"', '"reviewed_on": null')):
            self.baseline.write_text(value)
            self.original = self.baseline.read_bytes()
            code, output, error = self.run_check()
            self.assertEqual(code, 2)
            self.assertEqual(output, "")
            self.assertIn("ERROR:", error)

    def test_candidate_requires_review_and_cannot_overwrite(self):
        candidate = self.root / "candidate.json"
        code, _, error = self.run_check("--write-candidate", str(candidate))
        self.assertEqual(code, 0, error)
        self.assertIsNone(json.loads(candidate.read_text())["reviewed_on"])
        code, _, error = self.run_check("--write-candidate", str(candidate))
        self.assertEqual(code, 2)
        self.assertIn("File exists", error)
        code, _, error = self.run_check("--write-candidate", str(self.baseline))
        self.assertEqual(code, 2)
        self.assertIn("separate", error)

    def test_partial_fetch_cannot_create_candidate(self):
        self.source_path("claude-config").unlink()
        candidate = self.root / "candidate.json"
        code, _, error = self.run_check("--write-candidate", str(candidate))
        self.assertEqual(code, 2)
        self.assertIn("withheld", error)
        self.assertFalse(candidate.exists())

    def test_installed_skill_candidate_is_rejected_before_write(self):
        with self.assertRaisesRegex(ValueError, "installed skill"):
            catalog.write_candidate(catalog.ROOT / "skills/new-file.json", self.baseline, self.sources)

    def test_redirect_boundary(self):
        handler = catalog.SameHostRedirect()
        request = Request("https://learn.chatgpt.com/docs/models")
        for target in ("http://learn.chatgpt.com/docs/models", "https://example.com/", "https://user:pass@learn.chatgpt.com/"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                handler.redirect_request(request, None, 302, "Found", {}, target)
        redirected = handler.redirect_request(request, None, 302, "Found", {}, "https://learn.chatgpt.com/docs/models.md")
        self.assertEqual(redirected.full_url, "https://learn.chatgpt.com/docs/models.md")

    def test_source_size_limit_and_html_instead_of_markdown(self):
        with patch.object(catalog, "MAX_BYTES", 10), self.assertRaisesRegex(ValueError, "limit"):
            catalog.read_source("openai-client", self.root)
        with self.assertRaisesRegex(ValueError, "received HTML"):
            catalog.fingerprint("openai-client", "<!doctype html><main>Models gpt-6-sol</main>")

    def run_cli(self, *args):
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            code = catalog.main(list(args))
        return code, output.getvalue(), errors.getvalue()

    def test_list_sources_markdown_and_json_without_baseline_or_network(self):
        missing_baseline = str(self.root / "missing-baseline.json")
        with patch.object(catalog, "read_source", side_effect=AssertionError("unexpected read")):
            code, md_out, md_err = self.run_cli("--baseline", missing_baseline, "--list-sources")
            self.assertEqual(code, 0, md_err)
            self.assertEqual(md_err, "")
            for source_id, (url, kind, _) in catalog.ALL_SOURCES.items():
                self.assertIn(source_id, md_out)
                self.assertIn(kind, md_out)
                self.assertIn(url, md_out)

            code, json_out, json_err = self.run_cli("--baseline", missing_baseline, "--list-sources", "--format", "json")
            self.assertEqual(code, 0, json_err)
            self.assertEqual(json_err, "")
            payload = json.loads(json_out)
            by_id = {item["source"]: item for item in payload["sources"]}
            self.assertEqual(list(by_id.keys()), list(catalog.ALL_SOURCES.keys()))
            for source_id, (url, kind, _) in catalog.SOURCES.items():
                self.assertEqual(by_id[source_id], {"source": source_id, "group": "baseline", "kind": kind, "url": url})
            for source_id, (url, kind, _) in catalog.EXTENDED_SOURCES.items():
                self.assertEqual(by_id[source_id], {"source": source_id, "group": "extended", "kind": kind, "url": url})

    def test_source_filter_single_multiple_and_invalid(self):
        code, output, error = self.run_check("--source", "claude-config", "--format", "json")
        self.assertEqual(code, 0, error)
        findings = json.loads(output)["sources"]
        self.assertEqual([item["source"] for item in findings], ["claude-config"])

        # Reversed and duplicated flags still report in deterministic SOURCES order.
        code, output, error = self.run_check(
            "--source", "claude-release",
            "--source", "openai-client",
            "--source", "claude-release",
            "--format", "json",
        )
        self.assertEqual(code, 0, error)
        findings = json.loads(output)["sources"]
        self.assertEqual([item["source"] for item in findings], ["openai-client", "claude-release"])

        for bad in ("does-not-exist", "antigravity-models"):
            with self.subTest(bad=bad):
                code, output, error = self.run_check("--source", bad)
                self.assertEqual(code, 2)
                self.assertEqual(output, "")
                self.assertIn("ERROR:", error)
                if bad == "antigravity-models":
                    self.assertIn("--probe", error)

    def test_source_subset_withholds_candidate(self):
        candidate = self.root / "subset-candidate.json"
        code, output, error = self.run_check("--source", "openai-client", "--write-candidate", str(candidate))
        self.assertEqual(code, 2)
        self.assertEqual(output, "")
        self.assertIn("ERROR:", error)
        self.assertIn("withheld", error)
        self.assertFalse(candidate.exists())

        with self.assertRaisesRegex(ValueError, "all baseline sources"):
            catalog.write_candidate(candidate, self.baseline, {"openai-client": self.sources["openai-client"]})

        # Explicitly selecting every baseline source permits candidate creation.
        all_flags = []
        for source_id in catalog.SOURCES:
            all_flags.extend(["--source", source_id])
        code, _, error = self.run_check(*all_flags, "--write-candidate", str(candidate))
        self.assertEqual(code, 0, error)
        self.assertTrue(candidate.exists())
        self.assertEqual(set(json.loads(candidate.read_text())["sources"]), set(catalog.SOURCES))

    def test_timeout_validation_and_forwarding(self):
        for bad in ("0", "-1", "999", "120.1", "nan", "inf"):
            with self.subTest(timeout=bad):
                code, output, error = self.run_check("--timeout", bad)
                self.assertEqual(code, 2)
                self.assertEqual(output, "")
                self.assertIn("ERROR:", error)

        with self.assertRaises(ValueError):
            catalog.validate_timeout(True)

        fake_response = MagicMock()
        fake_response.read.return_value = self.source_path("openai-client").read_bytes()
        fake_response.__enter__.return_value = fake_response
        fake_opener = MagicMock()
        fake_opener.open.return_value = fake_response
        with patch.object(catalog, "build_opener", return_value=fake_opener):
            code, _, error = self.run_cli(
                "--baseline", str(self.baseline),
                "--source", "openai-client",
                "--timeout", "7.5",
            )
        self.assertEqual(code, 0, error)
        self.assertEqual(fake_opener.open.call_args.kwargs["timeout"], 7.5)

    def test_truncated_response_is_an_unknown_source_not_drift(self):
        fake_opener = MagicMock()
        fake_opener.open.return_value.__enter__.return_value.read.side_effect = IncompleteRead(b"partial")
        with patch.object(catalog, "build_opener", return_value=fake_opener):
            code, output, _ = self.run_cli("--baseline", str(self.baseline), "--source", "openai-client", "--format", "json")
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(output)["sources"][0]["status"], "error")

    def test_save_sources_happy_path_and_offline_replay(self):
        saved_dir = self.root / "captured" / "nested"
        self.assertFalse(saved_dir.exists())
        code, _, error = self.run_check("--save-sources", str(saved_dir))
        self.assertEqual(code, 0, error)
        self.assertTrue(saved_dir.is_dir())
        for source_id in catalog.SOURCES:
            expected_file = saved_dir / catalog.source_filename(source_id)
            self.assertTrue(expected_file.is_file())
            self.assertEqual(expected_file.read_text(encoding="utf-8"), self.source_path(source_id).read_text(encoding="utf-8"))

        # Replay directly from the captured directory without network access.
        code, report, error = self.run_cli("--baseline", str(self.baseline), "--source-dir", str(saved_dir))
        self.assertEqual(code, 0, error)
        self.assertEqual(report.count(": unchanged."), len(catalog.SOURCES))

        # Subset save captures only the selected source.
        subset_dir = self.root / "captured-subset"
        code, _, error = self.run_check("--source", "claude-config", "--save-sources", str(subset_dir))
        self.assertEqual(code, 0, error)
        self.assertEqual([p.name for p in subset_dir.iterdir()], ["claude-config.html"])

    def test_save_sources_security_and_overwrite_boundaries(self):
        # Refuse paths inside repository root and inside skills directory.
        inside_repo = catalog.ROOT / "tmp-unwanted-capture-dir"
        inside_skills = catalog.ROOT / "skills" / "tmp-unwanted-capture-dir"
        for target in (catalog.ROOT, inside_repo, inside_skills):
            with self.subTest(target=target):
                code, output, error = self.run_check("--save-sources", str(target))
                self.assertEqual(code, 2)
                self.assertEqual(output, "")
                self.assertIn("ERROR:", error)
                if target != catalog.ROOT:
                    self.assertFalse(target.exists())

        # Refuse symlink target (both live and dangling) and symlink pointing into repo.
        real_dir = self.root / "real-target"
        real_dir.mkdir()
        live_link = self.root / "live-link"
        live_link.symlink_to(real_dir)
        dangling_link = self.root / "dangling-link"
        dangling_link.symlink_to(self.root / "does-not-exist")
        repo_link = self.root / "repo-link"
        repo_link.symlink_to(catalog.ROOT)
        for target in (live_link, dangling_link, repo_link / "escaped-dir"):
            with self.subTest(symlink=target):
                code, output, error = self.run_check("--save-sources", str(target))
                self.assertEqual(code, 2)
                self.assertEqual(output, "")
                self.assertIn("ERROR:", error)
        self.assertEqual(list(real_dir.iterdir()), [])
        self.assertFalse((catalog.ROOT / "escaped-dir").exists())

        # Refuse non-directory path.
        regular_file = self.root / "not-a-dir.txt"
        regular_file.write_text("existing")
        code, _, error = self.run_check("--save-sources", str(regular_file))
        self.assertEqual(code, 2)
        self.assertIn("ERROR:", error)

        # Refuse overwriting an existing saved source without partial writes.
        existing_dir = self.root / "already-populated"
        existing_dir.mkdir()
        sentinel_file = existing_dir / "claude-config.html"
        sentinel_file.write_text("keep-me")
        code, output, error = self.run_check("--save-sources", str(existing_dir))
        self.assertEqual(code, 2)
        self.assertEqual(output, "")
        self.assertIn("ERROR:", error)
        self.assertEqual(sentinel_file.read_text(), "keep-me")
        self.assertEqual([p.name for p in existing_dir.iterdir()], ["claude-config.html"])

    def test_show_evidence_markdown_and_json(self):
        long_effort = "Reasoning effort guidance " + ("detail " * 40) + "end."
        extra_lines = [f"<p>Reasoning effort rule {i:02d} applies here.</p>" for i in range(1, 11)]
        updated = (
            "<main><p>Model aliases</p>"
            "<p>The model gpt-6.1-sol supports reasoning effort medium. Model access depends on the account and client.</p>"
            f"<p>{long_effort}</p>"
            + "".join(extra_lines)
            + "</main>"
        )
        self.source_path("claude-config").write_text(updated)

        # Default JSON omits category_evidence.
        code, default_out, _ = self.run_check("--format", "json")
        self.assertEqual(code, 1)
        default_finding = next(item for item in json.loads(default_out)["sources"] if item["source"] == "claude-config")
        self.assertNotIn("category_evidence", default_finding)

        # --show-evidence JSON bounds matched lines and line lengths.
        code, json_out, error = self.run_check("--show-evidence", "--format", "json")
        self.assertEqual(code, 1, error)
        sources = json.loads(json_out)["sources"]
        finding = next(item for item in sources if item["source"] == "claude-config")
        unchanged = next(item for item in sources if item["source"] == "openai-client")
        self.assertNotIn("category_evidence", unchanged)
        self.assertEqual(finding["changed_categories"], ["effort", "client-requirements"])
        effort_lines = finding["category_evidence"]["effort"]
        self.assertEqual(len(effort_lines), catalog.MAX_EVIDENCE_LINES)
        self.assertEqual(effort_lines, sorted(effort_lines))
        self.assertTrue(all(len(line) <= catalog.MAX_LINE_CHARS for line in effort_lines))
        self.assertTrue(any(line.endswith("...") for line in effort_lines))
        self.assertEqual(finding["category_evidence_truncated"]["effort"], 4)
        self.assertEqual(finding["category_evidence"]["client-requirements"], [])

        # --show-evidence Markdown renders bounded evidence and removal note.
        code, md_out, error = self.run_check("--show-evidence")
        self.assertEqual(code, 1, error)
        self.assertIn("Evidence (effort):", md_out)
        self.assertIn("Reasoning effort rule 01 applies here.", md_out)
        self.assertIn("(+4 more matched lines)", md_out)
        self.assertIn("Evidence (client-requirements): no current matching lines", md_out)

    def test_diff_dir_added_removed_lines_and_missing_previous(self):
        prev_dir = self.root / "prev-sources"
        prev_dir.mkdir()
        for source_id in catalog.SOURCES:
            shutil.copy2(self.source_path(source_id), prev_dir / catalog.source_filename(source_id))

        # Remove one previous source and corrupt another to verify graceful handling.
        (prev_dir / "claude-release.html").unlink()
        (prev_dir / "claude-models.html").write_text("<article>No main element here</article>")

        # Modify openai-client with >20 added lines (including a long line) and 1 removed line.
        path = self.source_path("openai-client")
        long_added = "- Added 00 long note " + ("segment " * 35) + "tail."
        added_bulk = "\n".join(f"- Added line {i:02d} in catalog." for i in range(1, 25))
        path.write_text(
            path.read_text().replace("Minimum version 2.1.284.", "Minimum version 2.2.0.")
            + f"\n\n{long_added}\n{added_bulk}\n"
        )

        code, json_out, error = self.run_check("--diff-dir", str(prev_dir), "--format", "json")
        self.assertEqual(code, 1, error)
        by_id = {item["source"]: item for item in json.loads(json_out)["sources"]}

        openai = by_id["openai-client"]
        self.assertEqual(openai["diff_status"], "compared")
        self.assertEqual(len(openai["added_lines"]), catalog.MAX_DIFF_LINES)
        self.assertEqual(openai["added_lines"], sorted(openai["added_lines"]))
        self.assertTrue(all(len(line) <= catalog.MAX_LINE_CHARS for line in openai["added_lines"]))
        self.assertTrue(any(line.endswith("...") for line in openai["added_lines"]))
        self.assertEqual(openai["diff_truncated"], {"added": 6, "removed": 0})
        self.assertEqual(openai["removed_lines"], ["Minimum version 2.1.284."])

        missing = by_id["claude-release"]
        self.assertEqual(missing["status"], "unchanged")
        self.assertEqual(missing["diff_status"], "missing_previous")
        self.assertEqual(missing["added_lines"], [])
        self.assertEqual(missing["removed_lines"], [])

        corrupt = by_id["claude-models"]
        self.assertEqual(corrupt["status"], "unchanged")
        self.assertEqual(corrupt["diff_status"], "previous_error")
        self.assertIn("main content missing", corrupt["diff_error"])

        code, md_out, error = self.run_check("--diff-dir", str(prev_dir))
        self.assertEqual(code, 1, error)
        self.assertIn("Normalized line diff:", md_out)
        self.assertIn("+ - Added line 01 in catalog.", md_out)
        self.assertIn("- Minimum version 2.1.284.", md_out)
        self.assertIn("(6 more added lines)", md_out)
        self.assertIn("Diff: previous saved source not found.", md_out)

        # Nonexistent diff-dir fails cleanly.
        code, _, error = self.run_check("--diff-dir", str(self.root / "no-such-dir"))
        self.assertEqual(code, 2)
        self.assertIn("ERROR:", error)

    def test_probe_antigravity_models_offline_extraction_and_stripping(self):
        probe_dir = self.root / "probe-sources"
        probe_dir.mkdir()
        antigravity_md = """# Choose a model

Antigravity gives you access to frontier reasoning models with configurable effort levels.
Use `/model` in Antigravity CLI v1.5.14 or desktop v2.38.0 to switch models.

| Model | Notes |
| --- | --- |
| ![](/assets/image/icons/models/gemini-9-fake.png)[Gemini Neon](/blog/gemini-9-unreleased-post) | Flagship planner, also called Gemini 4 Neon (`--model gemini-4-neon-xhigh`). |
| ![](/assets/image/icons/models/gemini.png)[Gemini Carbon](/docs/models/gemini-4-carbon) | Paid planner model with reasoning effort high. |
| ![](/assets/image/icons/models/gemini.png)[Gemini Helium](/blog/gemini-helium-in-google-antigravity) | Fast default executor (`--model gemini-helium-xhigh`). |
| ![](/assets/image/icons/models/gemini.png)Gemini 4 Hydrogen | Fast executor (`gemini-4-hydrogen`) alongside Gemini Hydrogen. |
| ![](/assets/image/icons/models/claude.svg)Claude Opus 5.5 | Partner model. |

Orchestrator (`gemini-pro-orchestrator`) pairs Gemini 3.8 Flash and Gemini 3.1 Pro on enterprise plans.
Personal Gemini API key, Gemini Enterprise, Gemini Team plans, and Gemini-compatible endpoints are documented separately.
See [Plans](/docs/plans/gemini-9-pro) for quota details.
"""
        (probe_dir / "antigravity-models.md").write_text(antigravity_md, encoding="utf-8")

        missing_baseline = str(self.root / "not-used-baseline.json")
        code, json_out, error = self.run_cli(
            "--baseline", missing_baseline,
            "--source-dir", str(probe_dir),
            "--probe", "antigravity-models",
            "--format", "json",
        )
        self.assertEqual(code, 0, error)
        payload = json.loads(json_out)
        self.assertEqual(payload["mode"], "probe")
        self.assertEqual(payload["exit_code"], 0)
        self.assertEqual(len(payload["sources"]), 1)
        item = payload["sources"][0]
        self.assertEqual(item["source"], "antigravity-models")
        self.assertEqual(item["group"], "extended")
        self.assertEqual(item["url"], "https://antigravity.google/docs/models")
        self.assertEqual(item["status"], "ok")
        self.assertRegex(item["content_sha256"], r"^[a-f0-9]{64}$")

        mentions = set(item["model_mentions"])
        for expected in (
            "gemini-4-neon",
            "gemini-4-carbon",
            "gemini-helium",
            "gemini-4-hydrogen",
            "gemini-4-neon-xhigh",
            "gemini-helium-xhigh",
            "gemini-neon",
            "gemini-carbon",
            "gemini-hydrogen",
            "gemini-3.8-flash",
            "gemini-3.1-pro",
            "gemini-pro-orchestrator",
            "claude-opus-5-5",
        ):
            self.assertIn(expected, mentions)
        for forbidden in ("gemini-9-fake", "gemini-9-unreleased-post", "gemini-9-pro", "gemini-compatible", "gemini-api", "gemini-enterprise"):
            self.assertFalse(any(forbidden in m for m in mentions), f"unexpected mention matching {forbidden}: {mentions}")

        self.assertGreater(item["category_counts"]["effort"], 0)
        self.assertGreater(item["category_counts"]["client-requirements"], 0)
        self.assertGreater(item["category_counts"]["skills-and-controls"], 0)
        self.assertEqual(item["category_counts"]["retirements"], 0)

        # Markdown output with --show-evidence and --save-sources.
        saved_probe = self.root / "saved-probe"
        code, md_out, error = self.run_cli(
            "--source-dir", str(probe_dir),
            "--probe", "antigravity-models",
            "--show-evidence",
            "--save-sources", str(saved_probe),
        )
        self.assertEqual(code, 0, error)
        self.assertIn("https://antigravity.google/docs/models", md_out)
        self.assertIn("gemini-4-neon-xhigh", md_out)
        self.assertIn("Category matches:", md_out)
        self.assertIn("Content SHA-256:", md_out)
        self.assertIn("Evidence (effort):", md_out)
        self.assertTrue((saved_probe / "antigravity-models.md").is_file())

        # Baseline sources must NOT extract Gemini mentions (preserves the baseline hashes).
        openai_text = self.source_path("openai-client").read_text() + "\n\nGemini 4 Neon and gemini-4-neon-xhigh note.\n"
        openai_mentions = catalog.fingerprint("openai-client", openai_text)["model_mentions"]
        self.assertFalse(any("gemini" in m for m in openai_mentions))

        # Invalid probe combinations fail closed.
        for bad_args in (
            ("--probe", "unknown-source"),
            ("--probe", "antigravity-models", "--source", "openai-client"),
            ("--probe", "antigravity-models", "--write-candidate", str(self.root / "c.json")),
        ):
            with self.subTest(bad_args=bad_args):
                code, _, error = self.run_cli("--source-dir", str(probe_dir), *bad_args)
                self.assertEqual(code, 2)
                self.assertIn("ERROR:", error)

    def test_probe_antigravity_models_fails_closed_on_missing_sentinel_or_models(self):
        probe_dir = self.root / "probe-bad"
        probe_dir.mkdir()
        cases = (
            ("missing_sentinel", "# Model catalog\n\nGemini 4 Neon and gemini-4-neon-xhigh support reasoning effort high across many clients and workflows.\n"),
            ("missing_models", "# Choose a model\n\nGemini Enterprise and Gemini API key documentation is temporarily unavailable while the catalog refreshes.\n"),
            ("html_instead_of_markdown", "<!doctype html><main><h1>Choose a model</h1><p>Gemini 4 Neon gemini-4-neon-xhigh</p></main>"),
        )
        for label, content in cases:
            with self.subTest(case=label):
                (probe_dir / "antigravity-models.md").write_text(content, encoding="utf-8")
                code, out, _ = self.run_cli(
                    "--source-dir", str(probe_dir),
                    "--probe", "antigravity-models",
                    "--format", "json",
                )
                self.assertEqual(code, 2)
                finding = json.loads(out)["sources"][0]
                self.assertEqual(finding["status"], "error")

    def test_concurrent_live_fetch_preserves_deterministic_order(self):
        expected_order = list(catalog.SOURCES.keys())
        raw_by_id = {sid: self.source_path(sid).read_text(encoding="utf-8") for sid in expected_order}
        barrier = threading.Barrier(len(expected_order), timeout=5)
        completion_order = []
        lock = threading.Lock()

        def fake_read(source_id, source_dir=None, timeout=catalog.DEFAULT_TIMEOUT):
            self.assertIsNone(source_dir)
            # Every worker must reach the barrier simultaneously, proving concurrent execution.
            barrier.wait()
            idx = expected_order.index(source_id)
            time.sleep(0.015 * (len(expected_order) - 1 - idx))
            with lock:
                completion_order.append(source_id)
            return raw_by_id[source_id]

        with patch.object(catalog, "read_source", side_effect=fake_read):
            report, observed = catalog.compare(catalog.load_baseline(self.baseline))

        self.assertEqual(report["exit_code"], 0)
        self.assertEqual([item["source"] for item in report["sources"]], expected_order)
        self.assertEqual(list(observed.keys()), expected_order)
        self.assertNotEqual(completion_order, expected_order)

    def test_probe_bullshitbench_lists_recommended_models_by_effort(self):
        probe_dir = self.root / "probe-benchmark"
        probe_dir.mkdir()
        results = (
            "rank,model,org,reasoning,avg_score,green_rate,red_rate\n"
            "1,google/gemini-4-neon@reasoning=xhigh,google,xhigh,1.7,0.84,0.03\n"
            "2,openai/gpt-6.3-astra@reasoning=low,openai,low,1.0,0.32,0.27\n"
            "3,anthropic/claude-opus-5.5@reasoning=max,anthropic,max,1.6,0.62,0.02\n"
        )

        def probe(text, *args):
            (probe_dir / "bullshitbench-v2.csv").write_text(text, encoding="utf-8")
            with patch.object(catalog, "skill_models", return_value=["gemini-4-neon", "gpt-6.3-astra", "claude-opus-5-6"]):
                code, output, error = self.run_cli("--source-dir", str(probe_dir), "--probe", "bullshitbench-v2", *args)
            self.assertEqual(error, "")
            return code, output

        def probe_json(text):
            code, output = probe(text, "--format", "json")
            return code, json.loads(output)["sources"][0]

        code, item = probe_json(results)
        self.assertEqual(code, 0)
        # Opus 5.5 results must not stand in for Opus 5.6.
        self.assertEqual(item["results"], [
            "claude-opus-5-6: no results yet",
            "gemini-4-neon xhigh: pushback 84%, accepted nonsense 3%",
            "gpt-6.3-astra low: pushback 32%, accepted nonsense 27%",
        ])
        self.assertIn("  - gpt-6.3-astra low: pushback 32%, accepted nonsense 27%", probe(results)[1])

        # The hash moves with recommended models only.
        self.assertEqual(probe_json(results.replace("0.62", "0.70"))[1]["content_sha256"], item["content_sha256"])
        _, added = probe_json(results + "4,anthropic/claude-opus-5.6@reasoning=low,anthropic,low,1.6,0.60,0.05\n")
        self.assertIn("claude-opus-5-6 low: pushback 60%, accepted nonsense 5%", added["results"])
        self.assertNotEqual(added["content_sha256"], item["content_sha256"])

        # An error page or renamed IDs must not read as "no results yet".
        for bad in ("<!doctype html><html></html>\n", results.replace("gemini-4-neon", "neon").replace("gpt-6.3-astra", "astra")):
            with self.subTest(bad=bad[:20]):
                code, item = probe_json(bad)
                self.assertEqual((code, item["status"]), (2, "error"))

        self.assertEqual({model.partition("-")[0] for model in catalog.skill_models()}, {"claude", "gemini", "gpt"})

    def test_probe_multiple_sources_order_and_diff_and_partial_save(self):
        probe_dir = self.root / "multi-probe"
        probe_dir.mkdir()
        shutil.copy2(self.source_path("openai-client"), probe_dir / "openai-client.md")
        ag_v1 = "# Choose a model\n\nGemini 4 Neon and gemini-4-neon-xhigh support reasoning effort high across Antigravity CLI and desktop clients.\n"
        ag_v2 = ag_v1 + "\nGemini 4 Carbon is now available on paid Google AI Pro plans.\n"
        (probe_dir / "antigravity-models.md").write_text(ag_v2, encoding="utf-8")

        prev_dir = self.root / "multi-probe-prev"
        prev_dir.mkdir()
        (prev_dir / "antigravity-models.md").write_text(ag_v1, encoding="utf-8")

        # Reversed --probe flags still output in deterministic ALL_SOURCES order.
        code, out, error = self.run_cli(
            "--source-dir", str(probe_dir),
            "--diff-dir", str(prev_dir),
            "--probe", "antigravity-models",
            "--probe", "openai-client",
            "--format", "json",
        )
        self.assertEqual(code, 0, error)
        items = json.loads(out)["sources"]
        self.assertEqual([item["source"] for item in items], ["openai-client", "antigravity-models"])
        self.assertEqual(items[0]["diff_status"], "missing_previous")
        self.assertEqual(items[1]["diff_status"], "compared")
        self.assertEqual(items[1]["added_lines"], ["Gemini 4 Carbon is now available on paid Google AI Pro plans."])

        # Partial fetch with --save-sources saves successful sources and skips the failed one.
        self.source_path("claude-config").unlink()
        partial_saved = self.root / "partial-saved"
        code, _, _ = self.run_check("--save-sources", str(partial_saved))
        self.assertEqual(code, 2)
        saved_names = {p.name for p in partial_saved.iterdir()}
        self.assertNotIn("claude-config.html", saved_names)
        self.assertEqual(len(saved_names), len(catalog.SOURCES) - 1)


if __name__ == "__main__":
    unittest.main()
