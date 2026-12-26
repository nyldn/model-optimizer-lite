# Model Optimizer Lite

**Decide when to keep your model, delegate one task, or switch.**

Model Optimizer Lite is a standalone skill for ChatGPT desktop, Codex, and Claude Code, with routing guidance that also covers T3 Code hosts. It weighs the work still ahead, the context already in the conversation, and the models and reasoning controls your client actually offers. You get a recommendation, the reason for it, and a next step you can act on.

[![Latest GitHub release](https://img.shields.io/github/v/release/nyldn/model-optimizer-lite?label=release)](https://github.com/nyldn/model-optimizer-lite/releases/latest)
[![Test workflow](https://github.com/nyldn/model-optimizer-lite/actions/workflows/test.yml/badge.svg)](https://github.com/nyldn/model-optimizer-lite/actions/workflows/test.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Quickstart](#quickstart) · [Example prompts](#example-prompts) · [How it works](#how-it-works) · [Why these recommendations](#why-these-recommendations) · [Update or remove](#update-or-remove) · [Maintainer checks](#maintainer-checks)

## Three decisions

| Decision | When it fits | What you get |
| --- | --- | --- |
| **Stay** | The current model can finish, and it already has useful context. | A reason to keep the model and effort, or a concrete blocker to resolve first. |
| **Delegate** | A distinct question, such as checking an untested assumption, benefits from a separate pass. | One bounded subagent run when authorized and supported, or a handoff you can use yourself. If you ask for parallel agents, a model for each one. |
| **Switch** | The remaining work needs a different capability. | An available model and effort recommendation, plus a session switch if authorized and supported or a handoff with the native picker action. |

## Quickstart

These steps use **v6.2.4**, which includes the December 25 catalog and the December 22 and 25 benchmark reviews. [Release notes](https://github.com/nyldn/model-optimizer-lite/releases/tag/v6.2.4)

### ChatGPT desktop and Codex

In a Codex conversation in the ChatGPT desktop app, CLI, or IDE extension, paste this into the composer.

```text
$skill-installer install the skill from https://github.com/nyldn/model-optimizer-lite/tree/v6.2.4/skills/model-optimizer-lite
```

Start a new conversation. In ChatGPT desktop, type `@` and select **Model Optimizer Lite**. In Codex, type `$model-optimizer-lite`. The desktop app can run this setup through its Codex conversation. For a project-only Codex installation, copy the complete `skills/model-optimizer-lite` directory from the release into the project's `.agents/skills/` directory. [OpenAI skill installation and discovery](https://learn.chatgpt.com/docs/build-skills)

### Claude Code

Clone the tagged release, or download its source archive from the release page.

```sh
git clone --depth 1 --branch v6.2.4 https://github.com/nyldn/model-optimizer-lite.git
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
2. **Match the recommendation to the remaining work.** Local results come first when available. The skill can use Artificial Analysis coding-agent or intelligence results for the relevant task, or BullshitBench for challenging a faulty premise. It checks the model version, effort, and test setup before comparing results. [The numbers behind its starting points](#why-these-recommendations)
3. **Act within the current request.** Model-choice questions return advice. During authorized work, the skill can send one bounded task to an available subagent and verify its result before integrating it. It runs several at once only when you ask for parallel agents or turn on OpenAI Ultra or Claude Ultracode. Cross-provider delegation requires a working connection the host already exposes. A session switch uses the client's supported controls and preserves saved defaults.

When execution is unavailable or you ask for advice only, a handoff can carry the goal, current state, evidence, constraints, checks already run, and the next question. The response distinguishes requested model and effort from the settings the host confirms. [Routing rationale and execution boundaries](docs/CONTEXTUAL-ROUTING.md)

### Model catalog

| Model family | Models covered | Where to check access |
| --- | --- | --- |
| <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-png/dark/openai.png"><img src="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-png/light/openai.png" width="22" height="22" alt=""></picture> **OpenAI GPT** | GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna | [Work and Codex model catalog](https://learn.chatgpt.com/docs/models) |
| <img src="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-svg/icons/claude-color.svg" width="22" height="22" alt=""> **Claude** | Fable 5.2, Opus 5.6, Sonnet 5.6, Haiku 5.5 | [Claude Code model controls](https://code.claude.com/docs/en/model-config) |
| <img src="https://raw.githubusercontent.com/lobehub/lobe-icons/c71762f85b4eb965f369de91a1063cd5cebbd623/packages/static-svg/icons/gemini-color.svg" width="22" height="22" alt=""> **Google Gemini** | Gemini 4 Neon | [Antigravity model catalog](https://antigravity.google/docs/models/) and the configured T3 Code provider |

This table follows the December 25 review. Opus 5.5 and Sonnet 5.5 remain available, including where 5.6 has not been enabled.

The December 18 review added a T3 Code pairing based on Theo's workflow. Use GPT-6.3 Astra for substantial coding and consider Gemini 4 Neon on a configured Antigravity route for a measured performance pass or independent review. Claude Opus 5.6 fits complex coding and review, and Fable 5.2 is an option when a difficult task stalls. Keep a model and effort you've explicitly chosen whenever they remain available. [Theo's model tier list](https://www.youtube.com/watch?v=B8VvqTBBnYE&t=250s) · [T3 Code](https://t3.codes/)

The skill records model IDs, effort controls, context defaults, and retirements. Use the executing client's picker and workspace policy to confirm your options. [Skill instructions](skills/model-optimizer-lite/SKILL.md) · [Upstream research](docs/UPSTREAM.md) · [Reviewed catalog snapshot](docs/catalog-snapshot.json)

## Why these recommendations

When nothing else settles the choice, the skill starts from three rules. They cover only the model versions named here and were reviewed on December 22, 2026, with the third updated on December 25. A model you have chosen and results from your own work come first.

| When | Start with | Instead of |
| --- | --- | --- |
| A smaller model has already fallen short | The next model up at `low` | The smaller model at `max` |
| GPT-6.2 Sol has fallen short | Sol at higher effort, up to `max`. If that isn't enough, GPT-6.3 Astra at `high` | Astra at `low` |
| You want a plan or premise challenged | Gemini 4 Neon at `xhigh`. If you don't have it, Opus 5.6 or Sonnet 5.6 | Sol, or Astra at `low` |

### Step up instead of maxing out

On CursorBench 4.1, a set of coding tasks taken from real Cursor sessions, each larger Claude model at `low` matches the smaller one at `max` and costs less per task.

| Step up to | Score | Cost per task | Instead of | Score | Cost per task |
| --- | ---: | ---: | --- | ---: | ---: |
| Sonnet 5.6 at `low` | 48.5% | $0.72 | Haiku 5.5 at `max` | 48.4% | $1.14 |
| Opus 5.6 at `low` | 58.9% | $2.27 | Sonnet 5.6 at `xhigh` | 57.0% | $2.57 |
| Opus 5.6 at `low` | 58.9% | $2.27 | Sonnet 5.6 at `max` | 58.9% | $6.24 |
| GPT-6.2 Sol at `low` | 38.4% | $0.36 | GPT-6 Luna at `max` | 32.8% | $0.15 |

The GPT step is different. Sol scores higher but costs more than twice as much, so it makes sense only once Luna has fallen short.

### Raise Sol before moving to Astra

At `low`, Astra scores below Sol at `medium` for a similar cost. It moves ahead at `high`, for about two and a half times the cost of Sol at `max`.

| Model and effort | CursorBench score | Cost per task |
| --- | ---: | ---: |
| GPT-6.2 Sol at `medium` | 50.5% | $0.79 |
| GPT-6.2 Sol at `xhigh` | 53.8% | $1.23 |
| GPT-6.2 Sol at `max` | 57.3% | $1.67 |
| GPT-6.3 Astra at `low` | 44.5% | $0.71 |
| GPT-6.3 Astra at `medium` | 56.5% | $1.86 |
| GPT-6.3 Astra at `high` | 62.1% | $4.27 |

FrontierCode 2.0 scores whether a maintainer would merge the code. There, Sol at `max` (43.8%, $1.29 a run) matches Astra at `max` (44.1%, $4.56 a run).

For coding, going from `xhigh` to `max` adds 3.5 points on CursorBench for about a third more cost. Artificial Analysis's coding index shows no gain from that step, so `xhigh` is a reasonable place to stop if cost matters more. For analysis and written briefs, Sol keeps improving up to `max` on Artificial Analysis's knowledge-work test.

### Challenge a plan with Neon

BullshitBench V2 asks 100 questions built on a false premise. It records how often a model clearly pushes back and how often it accepts the nonsense. The remaining answers are partial challenges or refusals. The table covers only the models this skill recommends. Some others scored higher than Neon, including older Claude models such as Opus 4.8.

| Model | Pushes back, lowest effort | Pushes back, top effort | Accepts nonsense, lowest effort | Accepts nonsense, top effort |
| --- | ---: | ---: | ---: | ---: |
| **Gemini 4 Neon** | 67% | **84%** | 12% | **3%** |
| Claude Sonnet 5.6 | 68% | 74% | 2% | 7% |
| Claude Opus 5.6 | 72% | 70% | 5% | 3% |
| Claude Fable 5.2 | 62% | 66% | 6% | 8% |
| GPT-6 Luna | 59% | 58% | 18% | 10% |
| Claude Haiku 5.5 | 53% | 57% | 8% | 8% |
| GPT-6.1 Terra | 54% | 53% | 10% | 8% |
| GPT-6.3 Astra | 32% | 52% | 27% | 7% |
| GPT-6.2 Sol | 46% | 42% | 25% | 17% |

The lowest effort tested was `none` for Luna and Terra and `low` for the others. The top effort was `xhigh` for Neon and `max` for the others.

All models answer the same questions, so two of them can also be compared one question at a time. Neon at `xhigh` clearly pushed back on 13 questions where Sonnet 5.6 at `max` didn't, and Sonnet on 3 where Neon didn't. Against Opus 5.6 at `low`, the count was 16 to 4. On most of the questions that only Neon clearly challenged, Sonnet and Opus flagged a problem but still engaged with the premise. Neon's lead is probably real, though each question was asked only once.

If you don't have Neon, use Opus 5.6 or Sonnet 5.6. The two are too close to separate, and more effort made no clear difference to either. Fable 5.2 at `max` is also too close to separate from them.

### Limits of this evidence

- Treat small gaps as ties. That means under about 14 points on BullshitBench, unless a question-by-question comparison shows a clear difference. CursorBench and FrontierCode publish no error margin, and Cursor warns that small differences may not be meaningful.
- Costs use API list prices, not what a subscription charges.
- BullshitBench does not measure how often a model rejects a sound plan. Check its objections before acting on them.
- The first two rules also draw on Artificial Analysis's [Intelligence Index](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index) and [Coding Agent Index](https://artificialanalysis.ai/agents/coding-agents). Its website terms don't allow republishing its scores, so follow the links to see them.

Sources: [CursorBench 4.1](https://cursor.com/cursorbench) by Cursor · [FrontierCode 2.0](https://cognition.com/frontiercode) by Cognition · [BullshitBench V2](https://github.com/petergpt/bullshit-benchmark) by Peter Gostev, MIT License · Review notes for [December 22](docs/UPSTREAM.md#december-22-benchmark-review) and [December 25](docs/UPSTREAM.md#december-25-benchmark-review)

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

Use a virtual environment for the maintainer dependencies. To review upstream changes, run `python3 scripts/check_catalog.py`. It compares the eight official OpenAI and Anthropic sources against the reviewed snapshot, reports changes for a maintainer to verify, and can probe Antigravity's public model catalog with `--probe antigravity-models` or BullshitBench results with `--probe bullshitbench-v2`. [Catalog review procedure](docs/CATALOG-CHECK.md)

| Resource | What it covers |
| --- | --- |
| [Behavior cases](tests/behavior-cases.md) | Scenarios for advice, explicit choices, and bounded delegation. |
| [Evaluation record](docs/EVALUATION.md) | Tested clients, recorded skill revisions, and limits of the results. |
| [Changelog](CHANGELOG.md) | Changes by release. |
| [Contributing](CONTRIBUTING.md) | Setup and checks for contributors. |

[MIT License](LICENSE) · Model family marks from [Lobe Icons](https://github.com/lobehub/lobe-icons)
