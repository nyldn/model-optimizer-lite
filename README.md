# Model Optimizer Lite

**Decide when to keep your model, delegate one task, or switch.**

Model Optimizer Lite is a standalone skill for ChatGPT desktop, Codex, and Claude Code, with routing guidance that also covers T3 Code hosts. It weighs the work still ahead, the context already in the conversation, and the models and reasoning controls your client actually offers. You get a recommendation, the reason for it, and a next step you can act on.

[![Latest GitHub release](https://img.shields.io/github/v/release/nyldn/model-optimizer-lite?label=release)](https://github.com/nyldn/model-optimizer-lite/releases/latest)
[![Test workflow](https://github.com/nyldn/model-optimizer-lite/actions/workflows/test.yml/badge.svg)](https://github.com/nyldn/model-optimizer-lite/actions/workflows/test.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Quickstart](#quickstart) · [Example prompts](#example-prompts) · [How it works](#how-it-works) · [Update or remove](#update-or-remove) · [Maintainer checks](#maintainer-checks)

## Three decisions

| Decision | When it fits | What you get |
| --- | --- | --- |
| **Stay** | The current model can finish, and it already has useful context. | A reason to keep the model and effort, or a concrete blocker to resolve first. |
| **Delegate** | A distinct question, such as checking an untested assumption, benefits from a separate pass. | One bounded subagent run when authorized and supported, or a handoff you can use yourself. If you ask for parallel agents, a model for each one. |
| **Switch** | The remaining work needs a different capability. | An available model and effort recommendation, plus a session switch if authorized and supported or a handoff with the native picker action. |

## Quickstart

These steps use **v6.0.5**, which includes the December 22 catalog. [Release notes](https://github.com/nyldn/model-optimizer-lite/releases/tag/v6.0.5)

### ChatGPT desktop and Codex

In a Codex conversation in the ChatGPT desktop app, CLI, or IDE extension, paste this into the composer.

```text
$skill-installer install the skill from https://github.com/nyldn/model-optimizer-lite/tree/v6.0.5/skills/model-optimizer-lite
```

Start a new conversation. In ChatGPT desktop, type `@` and select **Model Optimizer Lite**. In Codex, type `$model-optimizer-lite`. The desktop app can run this setup through its Codex conversation. For a project-only Codex installation, copy the complete `skills/model-optimizer-lite` directory from the release into the project's `.agents/skills/` directory. [OpenAI skill installation and discovery](https://learn.chatgpt.com/docs/build-skills)

### Claude Code

Clone the tagged release, or download its source archive from the release page.

```sh
git clone --depth 1 --branch v6.0.5 https://github.com/nyldn/model-optimizer-lite.git
```

Copy the complete `skills/model-optimizer-lite` folder into one of these locations. Create the parent directory if needed.

| Scope | Installed folder |
| --- | --- |
| All your Claude Code projects | `~/.claude/skills/model-optimizer-lite/` |
| One project | `<project>/.claude/skills/model-optimizer-lite/` |

Open Claude Code and type `/model-optimizer-lite`. If the skill is missing from the selector, run `/reload-skills`. [Claude Code skill discovery](https://code.claude.com/docs/en/skills)

### First run

Invoke the skill using your client's command, then append this question.

```text
The root cause is known and the patch touches one file. Should I keep my
current model and effort to make the fix and run the focused tests? Advice only.
```

An example answer would be **Stay**. Keep the current model and effort if it can finish the fix. It already has the diagnosis, and the focused tests provide a direct way to verify the patch.

The project ships a local skill for the clients above. ChatGPT on the web and mobile requires plugin distribution for this type of skill. [Delivery contract](docs/DELIVERY.md)

## Example prompts

| What you need | What to ask after invoking the skill |
| --- | --- |
| **Keep a model you chose** | “I selected Sol at High. Is that a good fit for extracting fields from these notes? Advice only.” |
| **Get a second opinion** | “Review this patch. Delegate one read-only check of the retry logic if a suitable reviewer is available. Verify its findings before including them.” |
| **Plan a swarm** | “I want parallel agents to label these bug reports, summarize the API changes, and check the payment queue for races. Is a swarm worth it, and which model should each agent use? Advice only.” |
| **Hand off a hard problem** | “The failure crosses three services and two fixes have failed. Recommend a model and effort for the remaining diagnosis. Give me a handoff I can paste into a new session.” |
| **Check a benchmark claim** | “These two benchmark results disagree. Which is more relevant to answering questions about this repository? Use the scores and setups I provided.” |

## How it works

1. **Check what the client can use.** Chat, Work, Codex, and Claude Code can expose different models and effort controls. The skill preserves explicit selections and reports unknown runtime identity when the host cannot verify it.
2. **Match the recommendation to the remaining work.** Local results come first when available. The skill can use Artificial Analysis coding-agent or intelligence results for the relevant task, or BullshitBench for challenging a faulty premise. It checks the model version, effort, and test setup before comparing results.
3. **Act within the current request.** Model-choice questions return advice. During authorized work, the skill can send one bounded task to an available subagent and verify its result before integrating it. It runs several at once only when you ask for parallel agents or turn on OpenAI Ultra or Claude Ultracode. Cross-provider delegation requires a working connection the host already exposes. A session switch uses the client's supported controls and preserves saved defaults.

When execution is unavailable or you ask for advice only, a handoff can carry the goal, current state, evidence, constraints, checks already run, and the next question. The response distinguishes requested model and effort from the settings the host confirms. [Routing rationale and execution boundaries](docs/CONTEXTUAL-ROUTING.md)

### Model catalog

| Model family | Models covered | Where to check access |
| --- | --- | --- |
| <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-png/dark/openai.png"><img src="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-png/light/openai.png" width="22" height="22" alt=""></picture> **OpenAI GPT** | GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna | [Work and Codex model catalog](https://learn.chatgpt.com/docs/models) |
| <img src="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-svg/icons/claude-color.svg" width="22" height="22" alt=""> **Claude** | Fable 5.2, Opus 5.6, Sonnet 5.6, Haiku 5.5 | [Claude Code model controls](https://code.claude.com/docs/en/model-config) |
| <img src="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-svg/icons/gemini-color.svg" width="22" height="22" alt=""> **Google Gemini** | Gemini 4 Neon | [Antigravity model catalog](https://antigravity.google/docs/models/) and the configured T3 Code provider |

This table follows the December 22 review. Opus 5.5 and Sonnet 5.5 remain available, including where 5.6 has not been enabled.

The December 18 review added a T3 Code pairing based on Theo's workflow. Use GPT-6.3 Astra for substantial coding and consider Gemini 4 Neon on a configured Antigravity route for a measured performance pass or independent review. Claude Opus 5.6 fits complex coding and review, and Fable 5.2 is an option when a difficult task stalls. Keep a model and effort you've explicitly chosen whenever they remain available. [Theo's model tier list](https://www.youtube.com/watch?v=B8VvqTBBnYE&t=250s) · [T3 Code](https://t3.codes/)

The skill records model IDs, effort controls, context defaults, and retirements. Use the executing client's picker and workspace policy to confirm your options. [Skill instructions](skills/model-optimizer-lite/SKILL.md) · [Upstream research](docs/UPSTREAM.md) · [Reviewed catalog snapshot](docs/catalog-snapshot.json)

## Update or remove

1. Find each copy you want to update. Codex user installs can live under `~/.codex/skills/` or `~/.agents/skills/`. Project copies live under `.agents/skills/` for Codex and `.claude/skills/` for Claude Code. Claude Code user copies live under `~/.claude/skills/`.
2. Move the old `model-optimizer-lite` folder to a backup outside all skill directories. Then rerun the installer with the desired release tag or copy the new directory into the same scope. Each scope has its own copy.
3. In a fresh conversation, invoke the skill and confirm that `metadata.version` in the installed `SKILL.md` matches the release you chose. If it does not appear, restart Codex or run `/reload-skills` in Claude Code. Keep the backup until the new copy works.

To remove the skill, move each installed copy outside its skill directory.

<details>
<summary>Migrate from the v4 plugin or CLAUDE.md policy</summary>

If Model Optimizer Lite appears under Plugins, disable or uninstall that copy through the client's plugin manager. Keep the standalone skill in your chosen scope.

The old `install.sh claude-md` command may also have added an always-on policy to a project's `CLAUDE.md`. Remove only the complete block between `<!-- model-optimizer-lite:start -->` and `<!-- model-optimizer-lite:end -->`, including the markers. Preserve the rest of the file. If a marker is missing, inspect the file before editing.

</details>

## Maintainer checks

The installed package is [`SKILL.md`](skills/model-optimizer-lite/SKILL.md) and optional [OpenAI display metadata](skills/model-optimizer-lite/agents/openai.yaml). Repository validation and catalog monitoring run outside the installed skill.

```sh
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -p '*_test.py' -v
python3 scripts/validate.py
python3 scripts/eval_manifest.py --check
git diff --check
```

Use a virtual environment for the maintainer dependencies. To review upstream changes, run `python3 scripts/check_catalog.py`. It compares the seven official OpenAI and Anthropic sources against the reviewed snapshot, reports changes for a maintainer to verify, and can probe Antigravity's public model catalog with `--probe antigravity-models`. [Catalog review procedure](docs/CATALOG-CHECK.md)

| Resource | What it covers |
| --- | --- |
| [Behavior cases](tests/behavior-cases.md) | Scenarios for advice, explicit choices, and bounded delegation. |
| [Evaluation record](docs/EVALUATION.md) | Tested clients, recorded skill revisions, and limits of the results. |
| [Changelog](CHANGELOG.md) | Changes by release. |
| [Contributing](CONTRIBUTING.md) | Setup and checks for contributors. |

[MIT License](LICENSE) · Model family marks from [Lobe Icons](https://github.com/lobehub/lobe-icons)
