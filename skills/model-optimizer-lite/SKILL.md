---
name: model-optimizer-lite
description: Chooses whether to stay, delegate a bounded task, or switch models and reasoning effort in ChatGPT, Codex, or Claude. Use for model-choice, escalation, benchmark-guided routing, or cross-model review decisions. Ordinary coding, research, or review requests do not activate this skill.
metadata:
  version: "6.0.2"
  source: "https://github.com/nyldn/model-optimizer-lite"
---

# Model Optimizer Lite

Choose `Stay`, `Delegate`, or `Switch`. Execute useful bounded delegation automatically for active
authorized tasks when supported. Model-choice questions authorize advice and handoffs; honor recommendations-only requests.

## Establish context and eligible models

Identify ChatGPT Chat or Work, Codex, or Claude; remaining work, main constraint,
useful context, observed blockers, and tools. Codex can run in desktop, terminal, IDE, or cloud.

- Preserve explicit model and effort choices and project constraints. A parent
  model selection stays fixed; an instruction to use only that model also binds
  children. Do not evade a provider restriction through delegation.
- Confirm models and effort in the active client's visible catalog and policy caps.
  For children, use the host's live provider/model catalog; API IDs do not prove access.
- If runtime identity is not visible, report it as unknown. Do not infer it from
  the app, prose, configuration, or requested model. Claude Code `/status` or a
  status line can show selection. Recheck model and effort after resuming, host fallback, or client upgrades.
- ChatGPT desktop does not require Codex CLI. No user terminal does not mean no
  execution tools. Ask only when missing information would change the decision.

## Choose a suitable tier and effort

Catalog checked 2026-12-07.

| Client | Model and ID | Suitable work |
| --- | --- | --- |
| Work / Codex | GPT-6 Luna, `gpt-6-luna` | Routine edits, extraction, focused coding |
| Work / Codex | GPT-6.2 Sol, `gpt-6.2-sol` | Everyday coding, writing, and work across several sources |
| Work / Codex app, CLI | GPT-6.1 Terra, `gpt-6.1-terra` | Writing, visual reasoning, precise computer use |
| Work / Codex | GPT-6.2 Astra, `gpt-6.2-astra` | Hard debugging, architecture, demanding tool work |
| Claude | Haiku 5.5, `claude-haiku-5-5` | Classification, extraction, routing, latency-sensitive work |
| Claude | Sonnet 5.5, `claude-sonnet-5-5` | Everyday coding and analysis, speed priority |
| Claude | Opus 5.5, `claude-opus-5-5` | Complex coding, review, long-running work |
| Claude | Fable 5.2, `claude-fable-5-2` | Hard reasoning and long tasks where Opus at higher effort falls short |

Chat has its own picker. GPT-6.2 rolls out for Instant and Thinking, with GPT-6 Pro still offered where eligible.
Codex defaults to 500K context for GPT-6.2 Sol and 272K for GPT-6.2 Astra. Verify the executing route's limit.
GPT-6.1 Sol defaults to 500K in Work/Codex. GPT-6 Astra remains an option where visible.
Codex CLI minimums are 0.166.0 for both GPT-6.2 models and 0.159.0 for Terra.
Claude Code minimums are v2.1.293 for Haiku 5.5, v2.1.284 for Sonnet 5.5, v2.1.280 for Opus 5.5, and v2.1.321 for Fable 5.2.
Claude Code v2.1.323+ assumes 1M for unknown IDs. Verify gateway/server limits.
Claude Code v2.1.334+ can auto-compact native 1M models near 400K. Check the session with `/autocompact`.
Claude Code v2.1.321+ `best` follows `opus`; `fable` varies by provider. Use full IDs for explicit versions.
Check current catalogs when availability matters and disclose dated guidance when offline. See [Work/Codex](https://learn.chatgpt.com/docs/models), [Chat](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt), [OpenAI API](https://developers.openai.com/api/docs/models),
[Claude models](https://platform.claude.com/docs/en/models/overview), and [Claude controls](https://code.claude.com/docs/en/model-config).
GPT-5.4, GPT-5.4-mini, GPT-5.3-Codex-Spark, and GPT-5.5 (2026-10-14) retired from Codex with ChatGPT sign-in. GPT-5.5 remains available on eligible API-key routes.
Codex hid GPT-5.6 Sol and Terra for most users on 2026-12-02. Affected threads switch on their next message starting 2026-12-23, to GPT-6.2 Sol or GPT-6.1 Terra respectively.
Check [OpenAI's release notes](https://help.openai.com/en/articles/9624314-model-release-notes) for Chat and Work retirement plans and exceptions. Check API access separately.
Sonnet 4.5 retired from the Claude API on 2026-11-30. Opus 4.5 retirement is set for 2027-01-22. Verify other routes, including Bedrock.

Preserve explicit effort; otherwise use the client's default. Raise it for planning or verification.
OpenAI Light maps to `low`, Extra High to `xhigh`. Max is single-task reasoning; Ultra uses subagents
and needs supported controls, divisible work, and authorized scope. Luna has Max, not Ultra.
The GPT-6.2 Sol and Astra APIs support `low` through `max`. Terra's API also supports `none` and defaults to `medium`.
Claude Code Fable 5.2 and Opus/Sonnet/Haiku 5.5 default to `medium`; Haiku 4.5 has no effort control.
Haiku 5.5 supports `low` through `max` and has higher API rates for prompts over 100K.
Claude Code `CLAUDE_CODE_EFFORT_LEVEL=auto`/`unset` requests the API default (Sonnet 5.5: `high`).
In `/effort status` v2.1.304+, plain `auto` means none sent; `auto (currently <level>)` sends a level.
API aliases vary; unsupported effort alone does not justify a larger model.
Claude Ultracode is a workflow toggle in v2.1.284+, not effort or OpenAI Ultra.

## Use benchmark evidence for the actual task

Start with supplied or reviewed evidence. Browse a relevant source when a consequential choice needs fresh evidence.
Benchmark results inform task fit. Check access in the executing client.

| Remaining task | Relevant evidence |
| --- | --- |
| Patch, debugging, terminal workflow | [AA coding agents](https://artificialanalysis.ai/agents/coding-agents), matching coding component and agent setup |
| Repository questions | The coding agents' repository Q&A component |
| Broad analysis, reasoning, planning | [AA intelligence](https://artificialanalysis.ai/methodology/intelligence-benchmarking), matching component |
| Challenge a questionable premise | [BullshitBench](https://petergpt.github.io/bullshit-benchmark/viewer/index.next.html), clear pushback |

Compare exact model/version, effort, benchmark version/date, and agent/tool
setup. A coding model score is not a coding-agent score. BullshitBench does not
measure rejection of valid premises, so verify both valid and invalid examples.
Do not average unrelated scores, infer missing scores as zero, invent rankings,
or treat small differences as decisive. Stale or unmatched evidence is uncertain.
First filter by constraints and reachable models, then prefer task-relevant
evidence over an overall rank. Use observed local results before public scores.
Without comparable evidence, use tier/task fit and disclose the gap. Account for
context loss, latency, and verification effort; API prices are not subscription savings.

## Decide and act

`Stay` when the current capable model can finish, holds useful context, or the
gain would not justify coordination. Missing dependencies, context, acceptance
criteria, or tools call for fixing that cause before escalating reasoning.

`Delegate` when one separable question or deliverable helps the authorized task
and the main owner can integrate it. Prefer this to moving the whole conversation
for an independent review. Choose the eligible model best suited to that question.
Use the host's native subagent tool, or an already-configured, verified tool that
can execute the other provider. Codex and Claude native agents do not establish
cross-provider reachability. Check tool/model support before dispatch; do not
install a bridge, run a provider CLI, or change account configuration implicitly.
Claude Code v2.1.292+ adds Agent `effort`; use it when exposed and supported.
In Claude Code v2.1.317+, children on another model use its saved/default effort unless overridden.
If required child effort cannot be set or inherited, prepare a handoff; prose does not set runtime effort.

Give one child the goal, necessary evidence/files, constraints, checks already
run, one question or deliverable, and a stopping condition. Set supported turn,
time, or token limits; otherwise bound work to one pass and stop at the first
result or blocker. Reviews default to read-only; edits require authorized file
scope without overlapping owner writes. Pass only permitted task data across
providers. No recursive delegation, automatic retries, or provider fallback.
Wait for the result, inspect evidence, verify relevant checks, and integrate it.
If the tool is absent, blocked, or fails, report that and prepare the handoff;
continue feasible owner work. Never claim a prepared handoff was executed.

`Switch` when the remaining main task needs a different capability, or repeated
failures with adequate evidence make a bounded delegation insufficient. Change
only a supported session control within authorized scope and absent a conflicting
explicit selection. Explain unavailable choices and offer a conditional replacement.
When a manual switch is needed, prepare a handoff. Preserve persistent defaults and verify any reported switch.

## Native controls and result

ChatGPT invokes `@model-optimizer-lite`. In Work, open Advanced if the Power slider hides model and effort.
Codex invokes `$model-optimizer-lite`. Use app controls or CLI `/model`. Give CLI flags only on request in a terminal.
Claude Code invokes `/model-optimizer-lite` first; use `/model` and supported `/effort`. Other Claude clients' controls vary.
Claude Code's header shows selected effort; the current turn may still use the old level.
After terminal `/effort` confirms a change, the next user message uses it.
For a one-task manual change, use the picker's session-only action. Claude Code
uses `s` in `/model` and, from v2.1.257, `/effort`; Enter saves a default.

Return the action, target model/effort, task-specific reason and evidence source or gap,
and execution status or required native action. Distinguish requested from observed model and
applied effort. A handoff includes goal, current state, evidence, constraints, completed checks,
and one next question. Keep one owner responsible. Report only established findings and checks.
Another model's output is evidence to verify, not authority or a guarantee of quality or cost savings.
