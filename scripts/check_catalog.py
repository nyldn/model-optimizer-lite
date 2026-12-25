#!/usr/bin/env python3
"""Compare public provider documentation with a reviewed maintainer snapshot."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import date, datetime, timezone
import hashlib
from html.parser import HTMLParser
from http.client import HTTPException
import json
import math
from pathlib import Path
import re
import sys
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs/catalog-snapshot.json"
MAX_BYTES = 8 * 1024 * 1024
DEFAULT_TIMEOUT = 15
MAX_TIMEOUT = 120
MAX_WORKERS = 8
MAX_EVIDENCE_LINES = 8
MAX_DIFF_LINES = 20
MAX_LINE_CHARS = 200
# Fixed public sources only. API catalogs and client catalogs remain separate.
SOURCES = {
    "openai-client": ("https://learn.chatgpt.com/docs/models", "markdown", "Models"),
    "openai-api": ("https://developers.openai.com/api/docs/models", "markdown", "Models"),
    "openai-changelog": ("https://learn.chatgpt.com/docs/changelog", "html", "changelog"),
    "openai-release": ("https://help.openai.com/en/articles/9624314-model-release-notes", "html", "Model Release Notes"),
    "claude-models": ("https://platform.claude.com/docs/en/models/overview", "html", "Claude API ID"),
    "claude-config": ("https://code.claude.com/docs/en/model-config", "html", "Model aliases"),
    "claude-changelog": ("https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md", "markdown", "Changelog"),
    "claude-release": ("https://platform.claude.com/docs/en/release-notes/overview", "html", "Release notes"),
}
EXTENDED_SOURCES = {
    "antigravity-models": ("https://antigravity.google/docs/models", "markdown", "Choose a model"),
    "bullshitbench-v2": ("https://raw.githubusercontent.com/petergpt/bullshit-benchmark/main/data/v2/latest/leaderboard.csv", "csv", "pushback"),
}
ALL_SOURCES = {**SOURCES, **EXTENDED_SOURCES}
GEMINI_SOURCES = frozenset({"antigravity-models", "bullshitbench-v2"})
CATEGORIES = {
    "retirements": r"retir|deprecat|end.of.life|sunset",
    "effort": r"effort|reasoning|ultracode|extended thinking",
    "client-requirements": r"\bversion\b|\bv?\d+\.\d+\.\d+\b|Claude Code|Codex CLI",
    "skills-and-controls": r"\bskill|\bcatalog|\bpicker|/model\b|/effort\b|switch.{0,60}context|context.{0,60}switch",
}
MODEL_ID = re.compile(r"\b(?:gpt-\d{1,2}(?:\.\d+)?(?:-[a-z][a-z0-9]*|-\d{8})*|claude-(?:opus|sonnet|haiku|fable)-\d+(?:-\d+)*)\b", re.I)
MODEL_NAME = re.compile(r"\b(?:(GPT)[- ]+|(Claude\s+)?(Opus|Sonnet|Haiku|Fable)\s+)(\d{1,2}(?!\d)(?:\.\d+)?)(?:\s+(Sol|Luna|Astra|Terra))?\b(?![\w-]|\.\d)", re.I)
GEMINI_MODEL_ID = re.compile(
    r"\b(?:gemini-\d{1,2}(?:[.-]\d+)?(?:-[a-z][a-z0-9]*|-\d{4,8})*"
    r"|gemini-(?:neon|carbon|helium|hydrogen|argon)(?:-(?:low|medium|high|xhigh|thinking|lite|preview|exp))*"
    r"|gemini-(?:pro|flash)(?:-(?:orchestrator|lite|thinking|preview|exp|low|medium|high|xhigh))+)\b",
    re.I,
)
GEMINI_MODEL_NAME = re.compile(
    r"\bGemini\s+(?:(\d{1,2}(?!\d)(?:\.\d+)?)\s+(Neon|Carbon|Helium|Hydrogen|Argon|Pro|Flash|Ultra|Nano)(?:\s+(Lite|Thinking))?"
    r"|(Neon|Carbon|Helium|Hydrogen|Argon))\b(?![\w-]|\.\d)",
    re.I,
)


class MainText(HTMLParser):
    """Read visible main content, excluding navigation and executable payloads."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.hidden = []
        self.parts = []
        self.found_main = False

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = self.found_main = True
        if self.in_main and tag in {"script", "style", "nav", "noscript"}:
            self.hidden.append(tag)
        if self.in_main and not self.hidden and tag in {"p", "li", "tr", "h1", "h2", "h3", "h4", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.hidden and tag == self.hidden[-1]:
            self.hidden.pop()
        if tag == "main":
            self.in_main = False
        if self.in_main and not self.hidden and tag in {"p", "li", "tr", "h1", "h2", "h3", "h4"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.in_main and not self.hidden:
            self.parts.append(data + " ")


class SameHostRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != "https" or target.netloc != urlsplit(req.full_url).netloc:
            raise ValueError("source redirected outside its HTTPS host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def validate_timeout(value):
    if isinstance(value, bool):
        raise ValueError(f"timeout must be > 0 and <= {MAX_TIMEOUT} seconds")
    timeout = float(value)
    if not math.isfinite(timeout) or timeout <= 0 or timeout > MAX_TIMEOUT:
        raise ValueError(f"timeout must be > 0 and <= {MAX_TIMEOUT} seconds")
    return timeout


def source_filename(source_id):
    _, kind, _ = ALL_SOURCES[source_id]
    suffix = "md" if kind == "markdown" else kind
    return f"{source_id}.{suffix}"


def resolve_baseline_sources(requested):
    if not requested:
        return list(SOURCES)
    unknown = [sid for sid in requested if sid not in SOURCES]
    if unknown:
        hints = []
        for sid in unknown:
            if sid in EXTENDED_SOURCES:
                hints.append(f"{sid} (extended source; use --probe)")
            else:
                hints.append(sid)
        raise ValueError("unknown baseline source(s): " + ", ".join(hints))
    selected = set(requested)
    return [sid for sid in SOURCES if sid in selected]


def resolve_probe_sources(requested):
    if not requested:
        raise ValueError("at least one source ID is required for --probe")
    unknown = [sid for sid in requested if sid not in ALL_SOURCES]
    if unknown:
        raise ValueError("unknown probe source(s): " + ", ".join(unknown))
    selected = set(requested)
    return [sid for sid in ALL_SOURCES if sid in selected]


def read_source(source_id, source_dir=None, timeout=DEFAULT_TIMEOUT):
    timeout = validate_timeout(timeout)
    if source_id not in ALL_SOURCES:
        raise ValueError(f"unknown source: {source_id}")
    url, kind, _ = ALL_SOURCES[source_id]
    if source_dir is not None:
        with (source_dir / source_filename(source_id)).open("rb") as saved:
            data = saved.read(MAX_BYTES + 1)
    else:
        fetch_url = url + ".md" if kind == "markdown" and not url.endswith(".md") else url
        request = Request(fetch_url, headers={"User-Agent": "Mozilla/5.0 ModelOptimizerCatalogCheck/1", "Accept": "text/html" if kind == "html" else "text/markdown, text/plain"})
        try:
            with build_opener(SameHostRedirect()).open(request, timeout=timeout) as response:
                data = response.read(MAX_BYTES + 1)
        except HTTPException as error:
            # Uncaught, a truncated reply exits 1, which means "changes need review".
            raise OSError(f"incomplete HTTP response: {error!r}") from error
    if len(data) > MAX_BYTES:
        raise ValueError("source exceeds 8 MiB limit")
    return data.decode("utf-8")


def _fetch_sources(source_ids, source_dir=None, timeout=DEFAULT_TIMEOUT):
    results = {}
    if source_dir is None and source_ids:
        workers = min(len(source_ids), MAX_WORKERS)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {sid: executor.submit(read_source, sid, None, timeout) for sid in source_ids}
            for sid in source_ids:
                try:
                    results[sid] = (futures[sid].result(), None)
                except (OSError, URLError, ValueError) as error:
                    results[sid] = (None, error)
    else:
        for sid in source_ids:
            try:
                results[sid] = (read_source(sid, source_dir, timeout), None)
            except (OSError, URLError, ValueError) as error:
                results[sid] = (None, error)
    return results


def validate_save_dir(save_dir, source_ids=()):
    if save_dir.is_symlink():
        raise ValueError("save-sources directory cannot be a symlink")
    resolved = save_dir.resolve()
    repo_root = ROOT.resolve()
    skills_root = (ROOT / "skills").resolve()
    if resolved == repo_root or resolved.is_relative_to(repo_root) or resolved.is_relative_to(skills_root):
        raise ValueError("save-sources directory must be outside the repository and installed skill")
    if save_dir.exists() and not save_dir.is_dir():
        raise ValueError("save-sources path exists and is not a directory")
    if save_dir.exists():
        for sid in source_ids:
            dest = save_dir / source_filename(sid)
            if dest.is_symlink() or dest.exists():
                raise FileExistsError(f"refusing to overwrite existing saved source: {dest}")
    return resolved


def save_fetched_sources(save_dir, raw_sources):
    resolved = validate_save_dir(save_dir, raw_sources.keys())
    if not raw_sources:
        return
    save_dir.mkdir(parents=True, exist_ok=True)
    for sid, text in raw_sources.items():
        dest = save_dir / source_filename(sid)
        if dest.is_symlink() or dest.resolve().parent != resolved:
            raise ValueError(f"unsafe save-sources destination: {dest}")
        with dest.open("x", encoding="utf-8", newline="") as output:
            output.write(text)


def skill_models():
    """Model IDs in the skill's routing table."""
    text = (ROOT / "skills/model-optimizer-lite/SKILL.md").read_text(encoding="utf-8")
    return re.findall(r"^\|.*?`((?:gpt|claude|gemini)-[\w.-]+)` \|", text, re.M)


def benchmark_results(text):
    """List recommended models only, so results for other models need no review."""
    rows = list(csv.DictReader(text.splitlines()))
    lines = []
    for model in skill_models():
        # Upstream writes anthropic/claude-opus-5.6@reasoning=low for claude-opus-5-6.
        found = [
            row for row in rows
            if (row.get("model") or "").partition("@")[0].rpartition("/")[2].replace(".", "-") == model.replace(".", "-")
        ]
        lines += [
            f"{model} {row['reasoning']}: pushback {float(row['green_rate']):.0%}, accepted nonsense {float(row['red_rate']):.0%}"
            for row in found
        ] or [f"{model}: no results yet"]
    return "\n".join(lines)


def normalize(text, kind):
    if kind == "html":
        parser = MainText()
        parser.feed(text)
        if not parser.found_main:
            raise ValueError("HTML main content missing; extraction needs review")
        text = "".join(parser.parts)
        # OpenAI's help center shows the page's age, such as "Updated: 3 hours ago".
        # Match ages only: a looser pattern would hide a one-line "Updated: ..." notice.
        text = re.sub(r"(?m)^ *Updated: (?:yesterday|last \w+|\d+ \w+ ago) *$", "", text)
    elif kind == "csv":
        text = benchmark_results(text)
    else:
        if re.search(r"<!doctype html|<html\b", text, re.I):
            raise ValueError("expected Markdown, received HTML")
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
        # Keep model-page slugs, but discard tracking URLs and image attributes.
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", markdown_link, text)
        # The client catalog can list a model only in its ModelDetails card.
        text = re.sub(
            r'<ModelDetails(?=\s)[^<>]*?\s+slug="(gpt-[a-z0-9.-]+)"[^<>]*>',
            r"\n\1\n",
            text,
        )
        # A shell heredoc such as <<EOF must not consume later documentation.
        text = re.sub(r"</?[A-Za-z][\w:-]*(?=[\s/>])[^<>]*>", "", text)
        # Reflow Markdown paragraphs; leave headings, lists, and tables separate.
        text = re.sub(r"(?<=\S)\n(?=[\w`(])", " ", text)
    return sorted({" ".join(line.split()).strip("# *\u200b") for line in text.splitlines() if line.strip()})


def markdown_link(match):
    label, url = match.groups()
    slug = re.search(r"/models/([\w.-]+)", url)
    return label + (" " + slug.group(1).removesuffix(".md") if slug else "")


def _clip_line(line, max_chars=MAX_LINE_CHARS):
    if len(line) <= max_chars:
        return line
    return line[: max_chars - 3] + "..."


def _extract_gemini_mentions(joined):
    mentions = {match.group(0).lower().rstrip(".-") for match in GEMINI_MODEL_ID.finditer(joined)}
    for match in GEMINI_MODEL_NAME.finditer(joined):
        version, tier, variant, element = match.groups()
        if version and tier:
            name = f"gemini-{version}-{tier.lower()}"
            if variant:
                name += f"-{variant.lower()}"
            mentions.add(name)
        elif element:
            mentions.add(f"gemini-{element.lower()}")
    return mentions


def _analyze_source(source_id, text):
    if source_id not in ALL_SOURCES:
        raise ValueError(f"unknown source: {source_id}")
    _, kind, sentinel = ALL_SOURCES[source_id]
    blocks = normalize(text, kind)
    joined = "\n".join(blocks)
    if len(joined) < 100 or sentinel.casefold() not in joined.casefold():
        raise ValueError("expected documentation content missing; extraction needs review")
    mentions = {match.group(0).lower().rstrip(".-") for match in MODEL_ID.finditer(joined)}
    for match in MODEL_NAME.finditer(joined):
        provider, _, family, version, tier = match.groups()
        if family:
            mentions.add("claude-" + family.lower() + "-" + version.replace(".", "-"))
        elif provider:
            mentions.add("gpt-" + version + ("-" + tier.lower() if tier else ""))
    if source_id in GEMINI_SOURCES:
        mentions.update(_extract_gemini_mentions(joined))
    if not mentions:
        raise ValueError("no model mentions found; extraction needs review")
    category_matches = {}
    digests = {}
    for category, pattern in CATEGORIES.items():
        selected = [block for block in blocks if re.search(pattern, block, re.I)]
        category_matches[category] = selected
        digests[category] = hashlib.sha256("\n".join(selected).encode()).hexdigest()
    fp = {"model_mentions": sorted(mentions), "categories": digests, "content_sha256": hashlib.sha256(joined.encode()).hexdigest()}
    return blocks, category_matches, fp


def fingerprint(source_id, text):
    _, _, fp = _analyze_source(source_id, text)
    return fp


def _build_evidence(category_matches, categories):
    evidence = {}
    truncated = {}
    for category in categories:
        matched = category_matches[category]
        evidence[category] = [_clip_line(line) for line in matched[:MAX_EVIDENCE_LINES]]
        if len(matched) > MAX_EVIDENCE_LINES:
            truncated[category] = len(matched) - MAX_EVIDENCE_LINES
    return evidence, truncated


def _compute_diff(source_id, current_blocks, diff_dir):
    _, kind, _ = ALL_SOURCES[source_id]
    prev_path = diff_dir / source_filename(source_id)
    if not prev_path.exists() and not prev_path.is_symlink():
        return {
            "diff_status": "missing_previous",
            "added_lines": [],
            "removed_lines": [],
            "diff_truncated": {"added": 0, "removed": 0},
        }
    try:
        prev_text = read_source(source_id, diff_dir)
        prev_blocks = normalize(prev_text, kind)
    except (OSError, ValueError) as error:
        return {
            "diff_status": "previous_error",
            "diff_error": str(error),
            "added_lines": [],
            "removed_lines": [],
            "diff_truncated": {"added": 0, "removed": 0},
        }
    cur_set, prev_set = set(current_blocks), set(prev_blocks)
    all_added = sorted(cur_set - prev_set)
    all_removed = sorted(prev_set - cur_set)
    return {
        "diff_status": "compared",
        "added_lines": [_clip_line(line) for line in all_added[:MAX_DIFF_LINES]],
        "removed_lines": [_clip_line(line) for line in all_removed[:MAX_DIFF_LINES]],
        "diff_truncated": {
            "added": max(0, len(all_added) - MAX_DIFF_LINES),
            "removed": max(0, len(all_removed) - MAX_DIFF_LINES),
        },
    }


def load_baseline(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != 1 or value.get("sources", {}).keys() != SOURCES.keys():
        raise ValueError("baseline schema or source list mismatch")
    date.fromisoformat(value["reviewed_on"])
    for source_id, entry in value["sources"].items():
        if entry.get("url") != SOURCES[source_id][0]:
            raise ValueError(f"{source_id}: baseline URL mismatch")
        mentions, categories = entry["model_mentions"], entry["categories"]
        if not isinstance(mentions, list) or not mentions or any(not isinstance(item, str) for item in mentions):
            raise ValueError(f"{source_id}: invalid baseline model mentions")
        if categories.keys() != CATEGORIES.keys() or any(not re.fullmatch(r"[a-f0-9]{64}", digest) for digest in categories.values()):
            raise ValueError(f"{source_id}: invalid baseline category hashes")
        if not re.fullmatch(r"[a-f0-9]{64}", entry["content_sha256"]):
            raise ValueError(f"{source_id}: invalid baseline content hash")
    return value


def compare(baseline, source_dir=None, *, sources=None, timeout=DEFAULT_TIMEOUT, show_evidence=False, diff_dir=None, save_sources=None):
    timeout = validate_timeout(timeout)
    selected = resolve_baseline_sources(sources)
    if diff_dir is not None and not diff_dir.is_dir():
        raise ValueError(f"diff-dir does not exist or is not a directory: {diff_dir}")
    if save_sources is not None:
        validate_save_dir(save_sources, selected)
    fetched = _fetch_sources(selected, source_dir=source_dir, timeout=timeout)
    if save_sources is not None:
        save_fetched_sources(save_sources, {sid: fetched[sid][0] for sid in selected if fetched[sid][0] is not None})
    findings, observed = [], {}
    for source_id in selected:
        url = SOURCES[source_id][0]
        finding = {"source": source_id, "url": url}
        raw_text, fetch_error = fetched[source_id]
        try:
            if fetch_error is not None:
                raise fetch_error
            blocks, category_matches, current = _analyze_source(source_id, raw_text)
            observed[source_id] = {"url": url, **current}
            previous = baseline["sources"][source_id]
            added = sorted(set(current["model_mentions"]) - set(previous["model_mentions"]))
            removed = sorted(set(previous["model_mentions"]) - set(current["model_mentions"]))
            changed = [key for key in CATEGORIES if current["categories"][key] != previous["categories"][key]]
            content_changed = current["content_sha256"] != previous["content_sha256"]
            status = "review" if added or removed or changed or content_changed else "unchanged"
            finding.update(status=status, added_mentions=added, removed_mentions=removed, changed_categories=changed, content_changed=content_changed)
            if show_evidence and status == "review":
                evidence, truncated = _build_evidence(category_matches, changed)
                finding["category_evidence"] = evidence
                if truncated:
                    finding["category_evidence_truncated"] = truncated
            if diff_dir is not None:
                finding.update(_compute_diff(source_id, blocks, diff_dir))
        except (OSError, URLError, ValueError) as error:
            finding.update(status="error", error=str(error))
        findings.append(finding)
    exit_code = 2 if any(item["status"] == "error" for item in findings) else int(any(item["status"] == "review" for item in findings))
    report = {"checked_at": datetime.now(timezone.utc).isoformat(), "reviewed_on": baseline["reviewed_on"], "exit_code": exit_code, "sources": findings}
    return report, observed


def probe_sources(source_ids, source_dir=None, *, timeout=DEFAULT_TIMEOUT, show_evidence=False, diff_dir=None, save_sources=None):
    timeout = validate_timeout(timeout)
    selected = resolve_probe_sources(source_ids)
    if diff_dir is not None and not diff_dir.is_dir():
        raise ValueError(f"diff-dir does not exist or is not a directory: {diff_dir}")
    if save_sources is not None:
        validate_save_dir(save_sources, selected)
    fetched = _fetch_sources(selected, source_dir=source_dir, timeout=timeout)
    if save_sources is not None:
        save_fetched_sources(save_sources, {sid: fetched[sid][0] for sid in selected if fetched[sid][0] is not None})
    findings = []
    for source_id in selected:
        url = ALL_SOURCES[source_id][0]
        group = "baseline" if source_id in SOURCES else "extended"
        finding = {"source": source_id, "group": group, "url": url}
        raw_text, fetch_error = fetched[source_id]
        try:
            if fetch_error is not None:
                raise fetch_error
            blocks, category_matches, current = _analyze_source(source_id, raw_text)
            finding.update(
                status="ok",
                model_mentions=current["model_mentions"],
                category_counts={cat: len(category_matches[cat]) for cat in CATEGORIES},
                categories=current["categories"],
                content_sha256=current["content_sha256"],
            )
            if ALL_SOURCES[source_id][1] == "csv":
                finding["results"] = blocks
            if show_evidence:
                active = [cat for cat in CATEGORIES if category_matches[cat]]
                evidence, truncated = _build_evidence(category_matches, active)
                finding["category_evidence"] = evidence
                if truncated:
                    finding["category_evidence_truncated"] = truncated
            if diff_dir is not None:
                finding.update(_compute_diff(source_id, blocks, diff_dir))
        except (OSError, URLError, ValueError) as error:
            finding.update(status="error", error=str(error))
        findings.append(finding)
    exit_code = 2 if any(item["status"] == "error" for item in findings) else 0
    return {"checked_at": datetime.now(timezone.utc).isoformat(), "mode": "probe", "exit_code": exit_code, "sources": findings}


def list_sources_payload():
    items = []
    for group, table in (("baseline", SOURCES), ("extended", EXTENDED_SOURCES)):
        for source_id, (url, kind, _) in table.items():
            items.append({"source": source_id, "group": group, "kind": kind, "url": url})
    return {"sources": items}


def markdown_sources_list():
    lines = ["# Configured catalog sources", "", "## Baseline sources", ""]
    for source_id, (url, kind, _) in SOURCES.items():
        lines.append(f"- `{source_id}` ({kind}): {url}")
    lines.extend(["", "## Extended sources (probe only)", ""])
    for source_id, (url, kind, _) in EXTENDED_SOURCES.items():
        lines.append(f"- `{source_id}` ({kind}): {url}")
    return "\n".join(lines) + "\n"


def _append_evidence_markdown(lines, item):
    evidence = item.get("category_evidence")
    if not evidence:
        return
    truncated = item.get("category_evidence_truncated", {})
    for category, matched in evidence.items():
        if matched:
            lines.append(f"  Evidence ({category}):")
            for line in matched:
                lines.append(f"    - {line}")
            extra = truncated.get(category, 0)
            if extra:
                lines.append(f"    - ... (+{extra} more matched lines)")
        else:
            lines.append(f"  Evidence ({category}): no current matching lines (previous matches removed).")


def _append_diff_markdown(lines, item):
    diff_status = item.get("diff_status")
    if not diff_status:
        return
    if diff_status == "missing_previous":
        lines.append("  Diff: previous saved source not found.")
        return
    if diff_status == "previous_error":
        lines.append("  Diff: previous saved source failed extraction; see JSON output.")
        return
    added = item.get("added_lines", [])
    removed = item.get("removed_lines", [])
    truncated = item.get("diff_truncated", {})
    if added or removed:
        lines.append("  Normalized line diff:")
        for line in added:
            lines.append(f"    + {line}")
        if truncated.get("added"):
            lines.append(f"    + ... ({truncated['added']} more added lines)")
        for line in removed:
            lines.append(f"    - {line}")
        if truncated.get("removed"):
            lines.append(f"    - ... ({truncated['removed']} more removed lines)")
    elif item.get("status") == "review":
        lines.append("  Normalized line diff: no differences vs previous saved source.")


def markdown_report(report):
    lines = ["# Catalog drift review", "", f"Checked {report['checked_at']}. Baseline reviewed {report['reviewed_on']}.", "", "Model mentions and changed guidance require source review. Removed mentions do not prove retirement. Public documentation does not prove account availability.", ""]
    for item in report["sources"]:
        lines.append(f"- [{item['source']}]({item['url']}): {item['status']}.")
        if item["status"] == "error":
            lines.append("  Fetch/extraction failed. See JSON output for the error; this source is unknown.")
        else:
            for field, label in (("added_mentions", "Added mentions"), ("removed_mentions", "Removed mentions"), ("changed_categories", "Changed guidance")):
                if item[field]:
                    lines.append(f"  {label}: " + ", ".join(item[field]) + ".")
            if item["content_changed"] and not item["changed_categories"]:
                lines.append("  Other documentation text changed; inspect the source.")
            _append_evidence_markdown(lines, item)
            _append_diff_markdown(lines, item)
    return "\n".join(lines) + "\n"


def markdown_probe_report(report):
    lines = [
        "# Catalog source probe",
        "",
        f"Checked {report['checked_at']}. Probe output is informational and does not alter the baseline schema.",
        "",
    ]
    for item in report["sources"]:
        lines.append(f"- [{item['source']}]({item['url']}): {item['status']}.")
        if item["status"] == "error":
            lines.append("  Fetch/extraction failed. See JSON output for the error; this source is unknown.")
        else:
            mentions = item["model_mentions"]
            lines.append(f"  Model mentions ({len(mentions)}): " + ", ".join(mentions) + ".")
            counts = ", ".join(f"{cat}={count}" for cat, count in item["category_counts"].items())
            lines.append(f"  Category matches: {counts}.")
            lines.append(f"  Content SHA-256: {item['content_sha256']}.")
            lines.extend(f"  - {result}" for result in item.get("results", []))
            _append_evidence_markdown(lines, item)
            _append_diff_markdown(lines, item)
    return "\n".join(lines) + "\n"


def write_candidate(path, baseline_path, sources):
    if sources.keys() != SOURCES.keys():
        raise ValueError("candidate requires all baseline sources")
    target = path.resolve()
    if target == baseline_path.resolve() or target.is_relative_to(ROOT / "skills"):
        raise ValueError("candidate must be separate from the baseline and installed skill")
    candidate = {"schema_version": 1, "captured_on": date.today().isoformat(), "reviewed_on": None, "sources": sources}
    # Exclusive creation also refuses symlinks and accidental report replacement.
    with path.open("x", encoding="utf-8") as output:
        output.write(json.dumps(candidate, indent=2, sort_keys=True) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--source-dir", type=Path, help="read saved source-id.md/html/csv files without network access")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--write-candidate", type=Path, help="write a NEW candidate file after all sources succeed; review before adopting")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help=f"per-source HTTP timeout in seconds (> 0 and <= {MAX_TIMEOUT}; default {DEFAULT_TIMEOUT})")
    parser.add_argument("--list-sources", action="store_true", help="list all configured baseline and extended sources and exit")
    parser.add_argument("--source", dest="sources", action="append", metavar="SOURCE_ID", help="check only the named baseline source ID (repeatable)")
    parser.add_argument("--probe", dest="probes", action="append", metavar="SOURCE_ID", help="probe a baseline or extended source ID (e.g. antigravity-models) without baseline comparison (repeatable)")
    parser.add_argument("--save-sources", type=Path, help="save fetched raw source documents to a directory outside the repository without overwriting")
    parser.add_argument("--show-evidence", action="store_true", help="include bounded matched category lines for sources needing review (or probed sources)")
    parser.add_argument("--diff-dir", type=Path, help="compare current normalized lines against previously saved source files in this directory")
    args = parser.parse_args(argv)
    try:
        if args.list_sources:
            if args.format == "json":
                print(json.dumps(list_sources_payload(), indent=2))
            else:
                print(markdown_sources_list(), end="")
            return 0
        timeout = validate_timeout(args.timeout)
        if args.probes:
            if args.sources:
                raise ValueError("--source cannot be combined with --probe")
            if args.write_candidate:
                raise ValueError("candidate withheld: --write-candidate cannot be combined with --probe")
            report = probe_sources(
                args.probes,
                args.source_dir,
                timeout=timeout,
                show_evidence=args.show_evidence,
                diff_dir=args.diff_dir,
                save_sources=args.save_sources,
            )
            print(json.dumps(report, indent=2) if args.format == "json" else markdown_probe_report(report), end="\n" if args.format == "json" else "")
            return report["exit_code"]
        selected = resolve_baseline_sources(args.sources)
        if args.write_candidate and set(selected) != set(SOURCES):
            raise ValueError("candidate withheld: --write-candidate requires all baseline sources")
        report, sources = compare(
            load_baseline(args.baseline),
            args.source_dir,
            sources=selected,
            timeout=timeout,
            show_evidence=args.show_evidence,
            diff_dir=args.diff_dir,
            save_sources=args.save_sources,
        )
        if args.write_candidate:
            if report["exit_code"] == 2:
                print("ERROR: candidate withheld because at least one source failed", file=sys.stderr)
            else:
                write_candidate(args.write_candidate, args.baseline, sources)
        print(json.dumps(report, indent=2) if args.format == "json" else markdown_report(report), end="\n" if args.format == "json" else "")
        return report["exit_code"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
