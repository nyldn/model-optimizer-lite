# Catalog drift checks

Run this maintainer check when reviewing upstream changes:

```sh
python3 scripts/check_catalog.py
python3 scripts/check_catalog.py --format json > /tmp/model-optimizer-catalog-report.json
```

The checker reads seven public baseline sources: OpenAI's client catalog, API
catalog, and ChatGPT/Codex changelog; Anthropic's model overview, Claude Code
model configuration and changelog, and Claude Platform release notes. Live
fetches run concurrently (up to seven workers) while preserving deterministic
source order in reports and snapshots. Every finding links to its source. It
uses Python's standard library, requires no account or API key, and makes no
inference calls.

Exit codes are `0` for no detected changes, `1` for changes needing review, and
`2` for a fetch, extraction, baseline, validation, or output error. A failed
source is unknown. Successful sources still appear in a partial report. JSON
includes the individual error details.

The reviewed baseline is [catalog-snapshot.json](catalog-snapshot.json), captured
on December 22, 2026, matching the skill's latest catalog review. Historical native
evaluations use their recorded skill snapshots. The baseline contains mentions and hashes,
without storing provider documentation or account data.

The checker compares normalized document text and four groups of guidance:
retirements, reasoning effort, client requirements, and skills or controls.
HTML extraction reads main content and excludes navigation, scripts, and styles.
Markdown extraction discards images and markup, reflows wrapped paragraphs, and
keeps model slugs from links and OpenAI model cards. Sorting and deduplication
avoid changes caused solely by block order or repeated text. Other text changes
also trigger source review.

This is a change detector. A new mention can describe an old or retired model.
A removed mention does not establish retirement. Client and API sources remain
separate, and neither proves account availability. Broad API catalogs can
mention models outside this skill's scope. Review the linked page to establish
what changed before editing the skill. A clean report does not prove semantic
correctness or native client discovery.

The seven baseline sources track OpenAI and Anthropic. When updating T3 Code
guidance, check the live host provider and model options and review provider
docs for any additional route, such as Antigravity (which can be inspected
directly with `--probe antigravity-models`).

## Source filtering, timeouts, and diagnostics

List all configured baseline and extended sources (with format kind and URL)
without making network calls or loading the baseline:

```sh
python3 scripts/check_catalog.py --list-sources
python3 scripts/check_catalog.py --list-sources --format json
```

Useful options for targeted checks and drift review:

- `--source <id>` (repeatable): restrict a baseline comparison to one or more
  baseline source IDs. Output stays in canonical source order. Unknown or
  extended-only IDs fail with exit code `2`. A strict subset cannot be combined
  with `--write-candidate`.
- `--timeout <seconds>`: set the per-source HTTP timeout (default `15`, must be
  `> 0` and `<= 120`).
- `--show-evidence`: for sources with status `review`, include bounded matched
  category lines (up to 8 sorted lines per changed category, max 200 characters
  per line) in Markdown and in JSON under `category_evidence` (with
  `category_evidence_truncated` counts when clipped).
- `--diff-dir <prev-dir>`: compare current normalized lines against previously
  saved `<source-id>.md` or `<source-id>.html` files in `<prev-dir>`, reporting
  up to 20 sorted added and 20 sorted removed lines (max 200 characters per
  line) with truncation counts (`added_lines`, `removed_lines`,
  `diff_truncated` in JSON; `+`/`-` lines in Markdown). Missing previous files
  are noted gracefully without failing the run.

Example combining targeted checking, evidence, and line diffs:

```sh
python3 scripts/check_catalog.py --source openai-changelog --show-evidence --diff-dir /tmp/model-optimizer-prev
```

## Probing Antigravity and other configured sources

`--probe <id>` (repeatable) inspects any baseline or extended source without
comparing against or altering the 7-source baseline schema. Extended sources
include `antigravity-models` (`https://antigravity.google/docs/models`), which
extracts Gemini model IDs and names (such as `gemini-4-neon`,
`gemini-4-carbon`, `gemini-helium`, `gemini-4-hydrogen`, and
`gemini-4-neon-xhigh`) alongside partner models while keeping baseline source
mention extraction unchanged.

```sh
python3 scripts/check_catalog.py --probe antigravity-models
python3 scripts/check_catalog.py --probe antigravity-models --format json
python3 scripts/check_catalog.py --probe antigravity-models --source-dir /tmp/model-optimizer-sources
```

Probe output reports extracted `model_mentions`, `category_counts`,
`content_sha256`, and the source URL, and also supports `--show-evidence`,
`--diff-dir`, `--save-sources`, and `--timeout`. Exit code is `0` on success
and `2` if any probed source fails fetch or extraction. `--probe` cannot be
combined with `--source` or `--write-candidate`.

## Reviewing and replacing the baseline

To capture a candidate without replacing the reviewed baseline:

```sh
python3 scripts/check_catalog.py --write-candidate /tmp/model-optimizer-catalog-candidate.json
```

The candidate requires all seven baseline sources to be selected and succeed.
Its `reviewed_on` value is `null`, so it cannot be used as a baseline until a
maintainer reviews the sources and sets that date. The checker refuses existing
output files, the active baseline path, and paths inside the installed skill
directory.

Read changed sources, decide whether each finding affects the skill, and make
any needed guidance edits directly in `skills/model-optimizer-lite/SKILL.md`.
After reviewing the candidate, set `reviewed_on` to the review date and replace
`docs/catalog-snapshot.json` as a normal local edit. Record decisions in
[UPSTREAM.md](UPSTREAM.md). Run the repository checks and relevant behavior
cases for guidance changes. The checker never rewrites the skill or baseline,
installs anything, schedules jobs, or publishes results.

## Capturing and replaying raw sources offline

To save fetched raw documents (`<source-id>.md` for Markdown sources,
`<source-id>.html` for HTML sources) for reproducible offline replays or later
`--diff-dir` comparisons:

```sh
python3 scripts/check_catalog.py --save-sources /tmp/model-optimizer-sources
python3 scripts/check_catalog.py --source-dir /tmp/model-optimizer-sources
```

`--save-sources` creates the target directory only after verifying it is not a
symlink and resolves outside the repository and installed skill directory. It
opens files exclusively and refuses to overwrite existing saved files.

Missing saved files in `--source-dir` count as errors. Do not commit raw
responses or local reports. Ordinary CI runs the synthetic regression tests
without contacting providers. Public sites may change markup, block clients, or
return negotiated content; update extraction deliberately after reviewing a
failure.
