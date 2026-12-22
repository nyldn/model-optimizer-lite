#!/usr/bin/env python3
"""Validate the repository's self-contained skill and documentation integrity."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import unquote

import yaml


ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SKILL_LOCAL_PATH_RE = re.compile(
    r"(?:file://|(?<![A-Za-z0-9:/._-])/(?:home|Users)/|(?<![A-Za-z0-9_])[A-Za-z]:\\)",
    re.IGNORECASE,
)
PRIVATE_PATH_RE = re.compile(
    r"(?:(?<![A-Za-z0-9:/._-])/(?:home|Users)/[A-Za-z0-9._-]+/|file:///)",
    re.IGNORECASE,
)
SETEXT_UNDERLINE_RE = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
# A list item, quote, table row, or rule above dashes is not a heading.
SETEXT_TEXT_RE = re.compile(r"^ {0,3}(?!(?:[-*+]|\d+[.)])[ \t]|[>|]|(?:-+|=+|\*{3,}|_{3,})[ \t]*$)(\S.*?)[ \t]*$")
EXTERNAL_LINK_SCHEMES = ("http://", "https://", "mailto:", "tel:", "data:", "javascript:")
PRIVATE_PATH_FILES = {
    "README.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "AGENTS.md",
    "CLAUDE.md",
    "tests/behavior-cases.md",
}
PRIVATE_PATH_PREFIXES = (
    "skills/",
    "docs/",
    "tests/evals/",
    "tests/eval-calibration/",
    ".github/",
)
MARKDOWN_DOC_FILES = (
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "AGENTS.md",
    "CLAUDE.md",
    "tests/behavior-cases.md",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_mapping(text, label):
    try:
        value = yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise ValueError(f"{label}: invalid YAML: {error}") from error
    require(isinstance(value, dict), f"{label} must be a YAML mapping")
    return value


def validate_package(root):
    skill_dir = root / "skills" / "model-optimizer-lite"
    for directory in (root / "skills", skill_dir):
        require(not directory.is_symlink(), f"symlink not allowed: {directory.relative_to(root)}")
        require(directory.is_dir(), f"missing directory: {directory.relative_to(root)}")
    actual = set()
    for path in skill_dir.rglob("*"):
        require(not path.is_symlink(), f"symlink not allowed: {path.relative_to(root)}")
        if path.is_file():
            actual.add(path.relative_to(skill_dir))
    expected = {Path("SKILL.md"), Path("agents/openai.yaml")}
    require(actual == expected, f"unexpected installed files: {sorted(map(str, actual ^ expected))}")
    return skill_dir


def validate_skill(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    require(match is not None, "SKILL.md frontmatter is missing or incomplete")
    frontmatter = load_mapping(match.group(1), "SKILL.md frontmatter")
    runtime_overrides = {"model", "effort", "context", "agent", "hooks", "allowed-tools", "disallowed-tools"} & frontmatter.keys()
    require(not runtime_overrides, f"skill frontmatter cannot set unconditional runtime overrides: {sorted(runtime_overrides)}")
    require(frontmatter.get("name") == "model-optimizer-lite", "unexpected skill name")
    description = frontmatter.get("description")
    require(isinstance(description, str) and bool(description.strip()), "description must be a nonempty string")
    require(len(description) <= 1024, "description must be at most 1024 characters")
    require("\n" not in description and "\r" not in description, "description must be single-line")
    require("<" not in description and ">" not in description, "description must not contain angle brackets")
    metadata = frontmatter.get("metadata")
    require(isinstance(metadata, dict), "skill metadata must be a mapping")
    version = metadata.get("version")
    require(isinstance(version, str) and bool(SEMVER_RE.fullmatch(version)), "skill version must be valid SemVer")
    require(version == "6.0.4", "unexpected skill version")
    require(metadata.get("source") == "https://github.com/nyldn/model-optimizer-lite", "unexpected skill source")
    require(bool(text[match.end():].strip()), "SKILL.md instructions must not be empty")
    require(len(text.splitlines()) <= 140, "SKILL.md should remain compact")
    require("references/" not in text and "scripts/" not in text, "installed skill must be self-contained")
    local_path = SKILL_LOCAL_PATH_RE.search(text)
    require(local_path is None, f"SKILL.md must not contain local absolute paths or file:// links: {local_path.group(0) if local_path else ''}")
    return text


def validate_ui(path):
    metadata = load_mapping(path.read_text(encoding="utf-8"), "openai.yaml")
    interface = metadata.get("interface")
    require(isinstance(interface, dict), "openai.yaml interface must be a mapping")
    require(interface.get("display_name") == "Model Optimizer Lite", "unexpected display name")
    require(interface.get("short_description") == "Choose the right model and reasoning effort", "unexpected short description")
    prompt = interface.get("default_prompt")
    require(isinstance(prompt, str) and "$model-optimizer-lite" in prompt, "default_prompt must invoke $model-optimizer-lite")


def list_public_files(root):
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        check=True,
        capture_output=True,
    ).stdout
    return [value.decode("utf-8") for value in listed.split(b"\0") if value]


def validate_public_files(root):
    candidates = list_public_files(root)
    blocked_paths = (
        re.compile(r"(^|/)research/"),
        re.compile(r"(^|/)Docs/"),
        re.compile(r"(^|/)\.claude/"),
        re.compile(r"\.(png|jpe?g|webp|gif|mov|mp4)$", re.IGNORECASE),
    )
    blocked_names = {"transcript.md", "example-claude.md", "internal-notes.md", "FABLE5_HANDOFF.md"}
    for relative in candidates:
        name = Path(relative).name
        secret_env = name.startswith(".env") and name != ".env.example"
        blocked = secret_env or name in blocked_names or any(pattern.search(relative) for pattern in blocked_paths)
        require(not blocked, f"blocked file present: {relative}")
    return candidates


def validate_private_paths(root, candidates=None):
    if candidates is None:
        candidates = list_public_files(root)
    for relative in sorted(candidates):
        normalized = Path(relative).as_posix()
        if normalized not in PRIVATE_PATH_FILES and not normalized.startswith(PRIVATE_PATH_PREFIXES):
            continue
        path = root / relative
        if not path.is_file() or path.is_symlink():
            continue
        text = path.read_text(encoding="utf-8")
        match = PRIVATE_PATH_RE.search(text)
        require(match is None, f"private path leak in {normalized}: {match.group(0) if match else ''}")


def validate_catalog_date(root, skill_text=None):
    snapshot_path = root / "docs" / "catalog-snapshot.json"
    if not snapshot_path.is_file():
        return
    try:
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"docs/catalog-snapshot.json: invalid JSON: {error}") from error
    require(isinstance(snapshot, dict), "docs/catalog-snapshot.json must be a JSON object")
    reviewed_on = snapshot.get("reviewed_on")
    require(isinstance(reviewed_on, str) and bool(ISO_DATE_RE.fullmatch(reviewed_on)), "docs/catalog-snapshot.json reviewed_on must be YYYY-MM-DD")
    if skill_text is None:
        skill_text = (root / "skills" / "model-optimizer-lite" / "SKILL.md").read_text(encoding="utf-8")
    expected = f"Catalog checked {reviewed_on}."
    require(expected in skill_text, f"SKILL.md catalog date mismatch: expected '{expected}' to match docs/catalog-snapshot.json")


def strip_fenced_code_blocks(text):
    lines = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        if not in_fence:
            match = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
            if match:
                token = match.group(1)
                rest = line[match.end():]
                if not (token[0] == "`" and "`" in rest):
                    in_fence = True
                    fence_char = token[0]
                    fence_len = len(token)
                    continue
            lines.append(line)
        else:
            if re.match(rf"^\s{{0,3}}{re.escape(fence_char)}{{{fence_len},}}\s*$", line):
                in_fence = False
    return "\n".join(lines)


def strip_inline_code(text):
    out = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "\\" and i + 1 < n:
            out.append(text[i:i + 2])
            i += 2
            continue
        if text[i] == "`":
            j = i
            while j < n and text[j] == "`":
                j += 1
            ticks = j - i
            k = j
            found = -1
            while k < n:
                if text[k] == "`":
                    end = k
                    while end < n and text[end] == "`":
                        end += 1
                    if end - k == ticks:
                        found = end
                        break
                    k = end
                else:
                    k += 1
            if found != -1:
                out.append(" ")
                i = found
            else:
                out.append(text[i:j])
                i = j
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def extract_markdown_links(text):
    cleaned = strip_inline_code(strip_fenced_code_blocks(text))
    links = []
    i = 0
    n = len(cleaned)
    while i < n:
        if cleaned[i] == "\\" and i + 1 < n:
            i += 2
            continue
        if cleaned[i] == "[":
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if cleaned[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if cleaned[j:j + 2] == "\n\n":
                    break
                if cleaned[j] == "[":
                    depth += 1
                elif cleaned[j] == "]":
                    depth -= 1
                j += 1
            if depth == 0 and j < n and cleaned[j] == "(":
                k = j + 1
                paren_depth = 1
                in_angle = False
                while k < n and paren_depth > 0:
                    if cleaned[k] == "\\" and k + 1 < n:
                        k += 2
                        continue
                    if cleaned[k:k + 2] == "\n\n":
                        break
                    ch = cleaned[k]
                    if ch == "<" and k == j + 1:
                        in_angle = True
                    elif ch == ">" and in_angle:
                        in_angle = False
                    elif not in_angle:
                        if ch == "(":
                            paren_depth += 1
                        elif ch == ")":
                            paren_depth -= 1
                    k += 1
                if paren_depth == 0:
                    raw = cleaned[j + 1:k - 1].strip()
                    if raw.startswith("<") and ">" in raw:
                        target = raw[1:raw.index(">")].strip()
                    else:
                        target = raw.split()[0] if raw else ""
                    links.append(re.sub(r"\\([()])", r"\1", target))
        i += 1
    return links


def heading_to_slug(heading):
    """Match GitHub: keep underscores, and turn every remaining space into its own hyphen."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    parts = re.split(r"`([^`]*)`", text)
    # Even parts are prose, where tags and _emphasis_ markers are not part of the heading text.
    for index in range(0, len(parts), 2):
        prose = re.sub(r"<[^>]+>", "", parts[index])
        parts[index] = re.sub(r"(?<!\w)(_+)(?=\S)(.+?)(?<=\S)\1(?!\w)", r"\2", prose)
    text = "".join(parts).strip().lower()
    return "".join(ch for ch in text if ch in " -_" or unicodedata.category(ch)[0] in "LMN").replace(" ", "-")


def extract_heading_slugs(text):
    seen = set()
    counts = {}
    lines = strip_fenced_code_blocks(text).splitlines()
    for line, following in zip(lines, lines[1:] + [""]):
        match = re.match(r"^\s{0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$", line)
        if not match and SETEXT_UNDERLINE_RE.match(following):
            # shortcut: one-line Setext headings only, extend if a document wraps one across lines.
            match = SETEXT_TEXT_RE.match(line)
        if not match:
            continue
        base = heading_to_slug(match.group(1))
        if not base:
            continue
        candidate = base
        if candidate in seen:
            suffix = counts.get(base, 1)
            while f"{base}-{suffix}" in seen:
                suffix += 1
            candidate = f"{base}-{suffix}"
            counts[base] = suffix + 1
        else:
            counts.setdefault(base, 1)
        seen.add(candidate)
    return seen


def validate_markdown_links(root):
    root_resolved = root.resolve()
    md_files = [root / rel for rel in MARKDOWN_DOC_FILES if (root / rel).is_file()]
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        md_files.extend(sorted(path for path in docs_dir.glob("*.md") if path.is_file()))
    slug_cache = {}
    for md_file in md_files:
        rel_source = md_file.relative_to(root).as_posix()
        text = md_file.read_text(encoding="utf-8")
        for target in extract_markdown_links(text):
            if target.lower().startswith(EXTERNAL_LINK_SCHEMES):
                continue
            require(bool(target), f"empty markdown link target in {rel_source}")
            path_part, has_anchor, anchor_part = target.partition("#")
            path_part = unquote(path_part.split("?", 1)[0])
            anchor = unquote(anchor_part)
            if not path_part:
                target_path = md_file.resolve()
            else:
                require(not Path(path_part).is_absolute(), f"broken local markdown link in {rel_source}: {target}")
                target_path = (md_file.parent / path_part).resolve()
                require(target_path.is_relative_to(root_resolved), f"markdown link escapes repository in {rel_source}: {target}")
                require(target_path.exists(), f"broken local markdown link in {rel_source}: {target}")
            if has_anchor:
                require(bool(anchor), f"broken markdown anchor in {rel_source}: {target}")
                require(target_path.is_file(), f"broken markdown anchor target in {rel_source}: {target}")
                if target_path.suffix.lower() == ".md":
                    if target_path not in slug_cache:
                        slug_cache[target_path] = extract_heading_slugs(target_path.read_text(encoding="utf-8"))
                    target_rel = target_path.relative_to(root_resolved).as_posix()
                    require(
                        anchor in slug_cache[target_path],
                        f"broken markdown anchor in {rel_source}: {target} (missing '#{anchor}' in {target_rel})",
                    )


def validate(root=ROOT, package_only=False):
    root = Path(root)
    skill_dir = validate_package(root)
    skill_text = validate_skill(skill_dir / "SKILL.md")
    validate_ui(skill_dir / "agents" / "openai.yaml")
    candidates = validate_public_files(root)
    if not package_only:
        validate_private_paths(root, candidates=candidates)
        validate_catalog_date(root, skill_text=skill_text)
        validate_markdown_links(root)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Validate the repository's self-contained skill and documentation integrity.")
    parser.add_argument("--package-only", action="store_true", help="Validate only the skill package and blocked public files.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root directory to validate.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        validate(root=args.root, package_only=args.package_only)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("OK: self-contained skill validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
