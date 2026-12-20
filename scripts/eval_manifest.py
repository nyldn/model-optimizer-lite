#!/usr/bin/env python3
"""Validate evaluation suites and compute deterministic audit SHA-256 hashes."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import yaml


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_SKILL_PLUGIN = "../../../skills/model-optimizer-lite"
FORBIDDEN_TOOLS = frozenset({
    "bash",
    "write",
    "edit",
    "multiedit",
    "notebookedit",
    "webfetch",
    "websearch",
})
VALID_GRADER_TYPES = frozenset({
    "llm",
    "tool_used",
    "regex",
    "contains",
    "exact",
    "script",
    "command",
})
MAX_TURNS_LIMIT = 20
TIMEOUT_SECONDS_LIMIT = 600


def is_pos_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def is_nonempty_str(value):
    return isinstance(value, str) and bool(value.strip())


def suite_sha256(cases):
    ordered = [data for _, data in sorted(cases, key=lambda item: item[0])]
    payload = json.dumps(ordered, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def load_case(path, rel, errors):
    if path.is_symlink() or path.parent.is_symlink():
        errors.append(f"{rel}: symlinks are not allowed in evaluation suites")
        return None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        errors.append(f"{rel}: failed to parse YAML: {error}")
        return None
    if not isinstance(data, dict):
        errors.append(f"{rel}: case definition must be a YAML mapping")
        return None
    return data


def validate_common_case(path, rel, data, suite_kind, root_resolved, seen_names, errors):
    schema_version = data.get("schema_version")
    if not isinstance(schema_version, str) or schema_version != "1.1":
        errors.append(f"{rel}: schema_version must be '1.1'")

    name = data.get("name")
    expected_name = path.parent.name
    if not is_nonempty_str(name):
        errors.append(f"{rel}: name must be a nonempty string")
    else:
        if name != expected_name:
            errors.append(f"{rel}: name '{name}' must match parent directory '{expected_name}'")
        if name in seen_names:
            errors.append(f"{rel}: duplicate case name '{name}' in {suite_kind}")
        seen_names.add(name)

    tags = data.get("tags")
    tag_set = set()
    if suite_kind == "evals":
        plugins = data.get("plugins")
        if not isinstance(plugins, list) or not all(is_nonempty_str(item) for item in plugins):
            errors.append(f"{rel}: plugins must be a list of nonempty strings")
        else:
            if REQUIRED_SKILL_PLUGIN not in plugins:
                errors.append(f"{rel}: plugins must include '{REQUIRED_SKILL_PLUGIN}'")
            expected_skill_dir = (root_resolved / "skills" / "model-optimizer-lite").resolve()
            for plugin in plugins:
                resolved = (path.parent / plugin).resolve()
                if not resolved.is_relative_to(root_resolved):
                    errors.append(f"{rel}: plugin path escapes repository: '{plugin}'")
                elif not resolved.exists():
                    errors.append(f"{rel}: plugin path does not exist: '{plugin}'")
                elif plugin == REQUIRED_SKILL_PLUGIN and (resolved != expected_skill_dir or not resolved.is_dir()):
                    errors.append(f"{rel}: plugin '{plugin}' must resolve to skills/model-optimizer-lite")

        if not isinstance(tags, list) or not tags or not all(is_nonempty_str(tag) for tag in tags):
            errors.append(f"{rel}: tags must be a nonempty list of strings")
        else:
            tag_set = set(tags)

        if not is_pos_int(data.get("runs")):
            errors.append(f"{rel}: runs must be a positive integer")
    else:
        if "runs" in data and data["runs"] is not None and not is_pos_int(data["runs"]):
            errors.append(f"{rel}: runs must be a positive integer when provided")

    execution = data.get("execution")
    if not isinstance(execution, dict):
        errors.append(f"{rel}: execution must be a mapping")
    else:
        if not is_nonempty_str(execution.get("model")):
            errors.append(f"{rel}: execution.model must be a nonempty string")
        if not is_nonempty_str(execution.get("prompt")):
            errors.append(f"{rel}: execution.prompt must be a nonempty string")

        max_turns = execution.get("max_turns")
        if not is_pos_int(max_turns) or max_turns > MAX_TURNS_LIMIT:
            errors.append(f"{rel}: execution.max_turns must be an integer between 1 and {MAX_TURNS_LIMIT}")

        timeout_seconds = execution.get("timeout_seconds")
        if not is_pos_int(timeout_seconds) or timeout_seconds > TIMEOUT_SECONDS_LIMIT:
            errors.append(f"{rel}: execution.timeout_seconds must be an integer between 1 and {TIMEOUT_SECONDS_LIMIT}")

        allowed_tools = execution.get("allowed_tools")
        if not isinstance(allowed_tools, list) or not all(is_nonempty_str(tool) for tool in allowed_tools):
            errors.append(f"{rel}: execution.allowed_tools must be a list of strings")
        else:
            if suite_kind == "calibration" and allowed_tools:
                errors.append(f"{rel}: calibration cases must use allowed_tools: []")
            for tool in allowed_tools:
                lowered = tool.lower()
                if lowered in FORBIDDEN_TOOLS:
                    errors.append(f"{rel}: forbidden tool in allowed_tools: {tool}")
                elif lowered == "agent" and (suite_kind != "evals" or "contextual-routing" not in tag_set):
                    errors.append(f"{rel}: tool 'Agent' is only allowed in eval cases tagged 'contextual-routing'")

    graders = data.get("graders")
    if not isinstance(graders, list) or not graders:
        errors.append(f"{rel}: graders must be a nonempty list of mappings")
    else:
        seen_grader_names = set()
        for index, grader in enumerate(graders):
            if not isinstance(grader, dict):
                errors.append(f"{rel}: graders[{index}] must be a mapping")
                continue
            grader_name = grader.get("name")
            if not is_nonempty_str(grader_name):
                errors.append(f"{rel}: graders[{index}].name must be a nonempty string")
            else:
                if grader_name in seen_grader_names:
                    errors.append(f"{rel}: duplicate grader name '{grader_name}'")
                seen_grader_names.add(grader_name)

            grader_type = grader.get("type")
            if not is_nonempty_str(grader_type) or grader_type not in VALID_GRADER_TYPES:
                errors.append(f"{rel}: graders[{index}] has invalid type '{grader_type}'")
            elif grader_type == "llm":
                if not is_nonempty_str(grader.get("criteria")):
                    errors.append(f"{rel}: llm grader '{grader_name}' must have nonempty criteria")
            elif grader_type == "tool_used":
                if not is_nonempty_str(grader.get("tool")):
                    errors.append(f"{rel}: tool_used grader '{grader_name}' must have nonempty tool")


def build_manifest(root=ROOT, tag=None):
    root = Path(root)
    root_resolved = root.resolve()
    errors = []

    skill_path = root / "skills" / "model-optimizer-lite" / "SKILL.md"
    if not skill_path.is_file() or skill_path.is_symlink():
        errors.append("missing skills/model-optimizer-lite/SKILL.md")
        skill_hash = None
    else:
        skill_hash = hashlib.sha256(skill_path.read_bytes()).hexdigest()

    evals_dir = root / "tests" / "evals"
    cal_dir = root / "tests" / "eval-calibration"

    eval_paths = sorted(evals_dir.glob("*/case.yaml")) if evals_dir.is_dir() else []
    cal_paths = sorted(cal_dir.glob("*/case.yaml")) if cal_dir.is_dir() else []

    if not eval_paths:
        errors.append("no eval cases found under tests/evals/*/case.yaml")
    if not cal_paths:
        errors.append("no calibration cases found under tests/eval-calibration/*/case.yaml")

    eval_cases = []
    seen_eval_names = set()
    for path in eval_paths:
        rel = path.relative_to(root).as_posix()
        data = load_case(path, rel, errors)
        if data is None:
            continue
        validate_common_case(path, rel, data, "evals", root_resolved, seen_eval_names, errors)
        eval_cases.append((rel, data))

    cal_cases = []
    seen_cal_names = set()
    good_stems = set()
    bad_stems = set()
    for path in cal_paths:
        rel = path.relative_to(root).as_posix()
        data = load_case(path, rel, errors)
        if data is None:
            continue
        validate_common_case(path, rel, data, "calibration", root_resolved, seen_cal_names, errors)
        cal_cases.append((rel, data))
        name = data.get("name")
        if is_nonempty_str(name):
            if name.endswith("-good") and len(name) > len("-good"):
                good_stems.add(name[:-5])
            elif name.endswith("-bad") and len(name) > len("-bad"):
                bad_stems.add(name[:-4])
            else:
                errors.append(f"{rel}: calibration case name '{name}' must end with '-good' or '-bad'")

    for stem in sorted(good_stems - bad_stems):
        errors.append(f"calibration case '{stem}-good' is missing matching '{stem}-bad' counterpart")
    for stem in sorted(bad_stems - good_stems):
        errors.append(f"calibration case '{stem}-bad' is missing matching '{stem}-good' counterpart")

    if errors:
        raise ValueError("\n".join(errors))

    if tag is not None:
        selected_evals = [(rel, data) for rel, data in eval_cases if tag in data.get("tags", [])]
        if not selected_evals:
            raise ValueError(f"no eval cases matched tag '{tag}'")
    else:
        selected_evals = eval_cases

    tag_counts = {}
    for _, data in selected_evals:
        for item in data["tags"]:
            tag_counts[item] = tag_counts.get(item, 0) + 1

    return {
        "skill_sha256": skill_hash,
        "eval_suite_sha256": suite_sha256(selected_evals),
        "calibration_suite_sha256": suite_sha256(cal_cases),
        "selected_tag": tag,
        "eval_count": len(selected_evals),
        "total_eval_count": len(eval_cases),
        "calibration_count": len(cal_cases),
        "eval_cases": [data["name"] for _, data in selected_evals],
        "calibration_cases": [data["name"] for _, data in cal_cases],
        "tags": dict(sorted(tag_counts.items())),
    }


def format_text(manifest):
    if manifest["selected_tag"] is not None:
        header = (
            f"OK: validated {manifest['total_eval_count']} eval cases "
            f"({manifest['eval_count']} selected for tag '{manifest['selected_tag']}') "
            f"and {manifest['calibration_count']} calibration cases"
        )
    else:
        header = (
            f"OK: validated {manifest['eval_count']} eval cases "
            f"and {manifest['calibration_count']} calibration cases"
        )
    tags_summary = ", ".join(f"{key}={value}" for key, value in manifest["tags"].items())
    return "\n".join([
        header,
        f"skill_sha256: {manifest['skill_sha256']}",
        f"eval_suite_sha256: {manifest['eval_suite_sha256']}",
        f"calibration_suite_sha256: {manifest['calibration_suite_sha256']}",
        f"tags: {tags_summary}",
    ])


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate evaluation cases and report deterministic audit SHA-256 hashes."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate all evaluation and calibration cases and print a concise summary.",
    )
    parser.add_argument(
        "--tag",
        default=None,
        help="Filter eval cases by tag for summary and eval_suite_sha256.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="Repository root directory (default: repo root).",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        manifest = build_manifest(root=args.root, tag=args.tag)
    except (ValueError, OSError) as error:
        for line in str(error).splitlines():
            print(f"ERROR: {line}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(manifest, indent=2, sort_keys=True))
    else:
        print(format_text(manifest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
