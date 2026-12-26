---
name: model-optimizer-lite
description: Chooses whether to stay, delegate a bounded task, or switch models and reasoning effort in ChatGPT, Codex, Claude, or T3 Code. Use for model-choice, escalation, benchmark-guided routing, cross-model review, or parallel-agent (swarm) model decisions. Ordinary coding, research, or review requests do not activate this skill.
metadata:
  version: "6.2.3"
  source: "https://github.com/nyldn/model-optimizer-lite"
---

# Model Optimizer Lite

Choose `Stay`, `Delegate`, or `Switch`. Execute useful bounded delegation automatically for active
authorized tasks when supported. Model-choice questions authorize advice and handoffs; honor recommendations-only requests.

## Establish context and eligible models

Identify the host and execution provider, remaining work, constraints, useful context, blockers, and tools.
In T3 Code, check the live provider instance, exact model, effort options, and child execution capability.

- Preserve explicit model and effort choices and project constraints. A parent
  model selection stays fixed; an instruction to use only that model also binds
  children. Do not evade a provider restriction through delegation.
- Confirm models and effort in the active client's visible catalog and policy caps.
  For children, use the host's live provider/model catalog; API IDs do not prove access. Unless the user or host has shown that a model is listed, make each recommendation of it conditional on that client's picker offering it. This covers the main pick, fallbacks, and suggestions to use another client.
- If runtime identity is not visible, report it as unknown. Do not infer it from
  the app, prose, configuration, or requested model. Claude Code `/status` or a
  status line can show selection. Recheck model and effort after resuming, host fallback, or client upgrades.
- ChatGPT desktop does not require Codex CLI. No user terminal does not mean no
  execution tools. Ask only when missing information would change the decision.

## Choose a suitable tier and effort

Catalog checked 2026-12-25.

| Client | Model and ID | Suitable work |
| --- | --- | --- |
| Work / Codex | GPT-6 Luna, `gpt-6-luna` | Routine edits, extraction, focused coding |
| Work / Codex | GPT-6.2 Sol, `gpt-6.2-sol` | Everyday coding, writing, and work across several sources |
| Work / Codex app, CLI | GPT-6.1 Terra, `gpt-6.1-terra` | Writing, visual reasoning, precise computer use |
| Work / Codex | GPT-6.3 Astra, `gpt-6.3-astra` | Substantial implementation, hard debugging, architecture |
| Claude | Haiku 5.5, `claude-haiku-5-5` | Classification, extraction, routing, latency-sensitive work |
| Claude | Sonnet 5.6, `claude-sonnet-5-6` | Everyday coding and analysis, speed priority |
| Claude | Opus 5.6, `claude-opus-5-6` | Complex coding, review, long-running work |
| Claude | Fable 5.2, `claude-fable-5-2` | Hard reasoning and long tasks where Opus at higher effort falls short |
| T3 Code / Antigravity | Gemini 4 Neon, `gemini-4-neon` | Measured performance work and independent review |

Chat and Work are combining on Plus, Pro, and eligible Business (Enterprise beta) on Instant with optional auto-escalation across Sol and Astra; Codex stays separate. Separate Chat pickers remain; Free and Go default to GPT-6 Luna, and eligible accounts offer GPT-6 Pro.
Codex defaults to 272K context for GPT-6.3 Astra and 500K for GPT-6.2 Sol. Verify the executing route's limit and recheck Astra selections after a Work rollout.
With ChatGPT sign-in, GPT-6.3 Astra needs Codex CLI 0.177.1+. Use 0.166.0+ for GPT-6.2 Sol and Astra and 0.159.0+ for Terra.
Claude Code minimums are v2.1.354 for Opus and Sonnet 5.6, v2.1.321 for Fable 5.2, v2.1.293 for Haiku 5.5, v2.1.284 for Sonnet 5.5, and v2.1.280 for Opus 5.5.
Use Opus or Sonnet 5.5 where 5.6 is not offered: Enterprise and Claude apps gateways need an admin to enable it, and Bedrock Mantle and some regions lack it. Opus 5.6 requires 30-day data retention unless the organization is eligible for zero retention; Opus 5.5 does not.
Claude Code v2.1.323+ assumes 1M for unknown IDs. Verify gateway limits and use `/autocompact` to check the threshold, often near 400K on native 1M models from v2.1.334.
Claude Code v2.1.321+ `best` follows `opus`; `fable` varies by provider. Upgrading to v2.1.354 can move an account-saved 5.5 pick to 5.6; model IDs in settings stay. To keep an explicit version as the saved default, use its full ID, such as `/model claude-opus-5-5`. Typed `/model` names save a default, so do not suggest them for session-only changes.
Check current catalogs when availability matters and disclose dated guidance when offline. See [Work/Codex](https://learn.chatgpt.com/docs/models), [Chat](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt), [OpenAI API](https://developers.openai.com/api/docs/models),
[Claude models](https://platform.claude.com/docs/en/models/overview), and [Claude controls](https://code.claude.com/docs/en/model-config).
GPT-5.4, GPT-5.4-mini, GPT-5.3-Codex-Spark, and GPT-5.5 (2026-10-14) retired from Codex with ChatGPT sign-in. GPT-5.5 remains available on eligible API-key routes.
On 2026-12-23, GPT-5.6 Sol retired from Chat, and GPT-5.6 Sol and Terra retired from Work and Codex with ChatGPT sign-in, for most users. Affected Codex threads switch on their next message to GPT-6.2 Sol or GPT-6.1 Terra respectively, if the account has access. Affected chats use the latest available model at the same thinking level.
Daybreak Blue keeps both, workspaces with UAE inference residency keep Terra for now, and GPT-5.6 Luna stays in Work and Codex. Check [OpenAI's release notes](https://help.openai.com/en/articles/9624314-model-release-notes) for exceptions. The OpenAI API is not affected; check access there separately.
Sonnet 4.5 retired from the Claude API on 2026-11-30. Opus 4.5 retirement is set for 2027-01-22. Verify other routes, including Bedrock.

Preserve explicit effort or start from the route's default. Raise it for planning or verification. Unsupported effort alone does not justify a larger model.
OpenAI Light maps to `low`, Extra High to `xhigh`. Max is single-task reasoning. Ultra (Pro on ChatGPT's Pro slider) needs available subagents, divisible work, and authorization. Luna tops out at Max.
The OpenAI API supports `low` through `max` on GPT-6.2 Sol, GPT-6.2 Astra, and GPT-6.3 Astra. Terra's API also supports `none` and defaults to `medium`.
In T3 Code, use the exposed provider option for effort. Antigravity can expose Neon's `thought_level` from `low` through `xhigh`.
Check [Antigravity model availability](https://antigravity.google/docs/models/) before recommending Neon on a new route.
GPT-6.3 Astra can use [Persistent mode](https://learn.chatgpt.com/docs/long-running-work) on supported Codex routes. Persistent mode fixes effort while active. Use it only for authorized long-running work with a stopping condition when the user has no conflicting effort choice. The Responses API's beta persistent reasoning requires omitting fixed effort.
Claude Code Fable 5.2, Opus/Sonnet 5.5 and 5.6, and Haiku 5.5 default to `medium`; effort saved for 5.5 does not carry to 5.6. Haiku 4.5 has no effort control. Haiku 5.5 supports `low` through `max` and has higher API rates for prompts over 100K.
Claude Code `CLAUDE_CODE_EFFORT_LEVEL=auto`/`unset` requests the API default (Fable 5.2 and Sonnet 5.5: `high`; Opus and Sonnet 5.6: `medium`), subject to managed effort settings.
In `/effort status` v2.1.304+, plain `auto` means none sent; `auto (currently <level>)` sends a level.
Claude Ultracode is a workflow toggle in v2.1.284+, distinct from effort and OpenAI Ultra.

## Use benchmark evidence for the actual task

Start with supplied or reviewed evidence. Browse when a consequential choice needs fresh evidence.
[Theo's Dec 16 T3 Code experience](https://www.youtube.com/watch?v=B8VvqTBBnYE&t=250s) favors GPT-6.3 Astra for coding, Neon for measured performance and a second pass, and Fable 5.2 when work stalls. Treat this as practitioner evidence. Preserve explicit choices and verify access.

| Remaining task | Relevant evidence |
| --- | --- |
| Patch, debugging, terminal workflow | [AA coding agents](https://artificialanalysis.ai/agents/coding-agents), matching coding component and agent setup |
| Repository questions | The coding agents' repository Q&A component |
| Broad analysis, reasoning, planning | [AA intelligence](https://artificialanalysis.ai/methodology/intelligence-benchmarking), matching component |
| Challenge a questionable premise | [BullshitBench](https://petergpt.github.io/bullshit-benchmark/viewer/index.next.html), clear pushback |

Results from those benchmarks, reviewed 2026-12-22 unless noted, suggest these starting points for the named versions only. Explicit choices and local results come first.
- Once a smaller model has fallen short on the task, step up instead of maxing it out: Sonnet 5.6 at `low` over Haiku 5.5 at `max`, Opus 5.6 at `low` over Sonnet 5.6 at `xhigh` or `max`, and GPT-6.2 Sol at `low` over GPT-6 Luna at `max`. A request for more effort does not show that it fell short.
- Sol to Astra is the exception. Raise Sol as far as `max`, for coding as well as analysis, before moving to GPT-6.3 Astra at `high`. Avoid Astra at `low` for judgment.
- To challenge a plan or premise (reviewed 2026-12-25), prefer Gemini 4 Neon at `xhigh`. If it isn't available, use Opus 5.6 or Sonnet 5.6, which came next among the recommended models; raising their effort made no clear difference. Of those models, Sol, and Astra at `low`, scored lowest on this.

Compare exact model/version, effort, benchmark version/date, and agent/tool setup. A coding model score is not a coding-agent score. BullshitBench does not measure rejection of valid premises, so verify both valid and invalid examples.
Do not average unrelated scores, infer missing scores as zero, invent rankings, or treat small differences as decisive. Stale or unmatched evidence is uncertain.
First filter by constraints and reachable models, then prefer task-relevant evidence over an overall rank. Use observed local results before public scores. Without comparable evidence, use tier/task fit and disclose the gap.
Account for context loss, latency, and verification effort; API prices are not subscription savings.

## Decide and act

`Stay` when the current capable model can finish, holds useful context, or the
gain would not justify coordination. Missing dependencies, context, acceptance
criteria, or tools call for fixing that cause before escalating reasoning.

`Delegate` when one separable question or deliverable helps the authorized task and the main owner can integrate it. Prefer this to moving the whole conversation for an independent review. Choose the eligible model best suited to that question.
Use the host's native subagent tool, or an already-configured, verified tool that
can execute the other provider. Codex and Claude native agents do not establish
cross-provider reachability. Check tool/model support before dispatch; do not
install a bridge, run a provider CLI, or change account configuration implicitly.
Claude Code v2.1.292+ adds Agent `effort`; use it when exposed and supported.
In Claude Code v2.1.317+, children on another model use its saved/default effort unless overridden.
If required child effort cannot be set or inherited, prepare a handoff; prose does not set runtime effort.

Give each child the goal, necessary evidence/files, constraints, checks already
run, one question or deliverable, and a stopping condition. Set supported turn,
time, or token limits; otherwise bound work to one pass and stop at the first
result or blocker. Request read-only review findings with evidence, impact, and confidence. Verify findings before making changes.
Edits require authorized file scope without overlapping owner writes. Pass only permitted task data across providers. No recursive delegation, automatic retries, or provider fallback.
Wait for the result, inspect evidence, verify relevant checks, and integrate it.
If the tool is absent, blocked, or fails, report that and prepare the handoff; continue feasible owner work. Never claim a prepared handoff was executed.

`Delegate` to several children at once (a swarm) only when the user asks for parallel agents or turns on OpenAI Ultra or Claude Ultracode; otherwise suggest it in one line. It fits independent questions or file scopes, especially read-heavy review, research, or triage.
Keep small, sequential, coupled, or same-file work with one owner, since every child adds token use. Start with three to five children, each within the limits above.
Where the host can set a child's model, choose one per piece: Luna at `high` or Haiku for clear, repeatable scans; Sonnet for most Claude pieces; the parent's Sol or Astra model and effort for most Codex pieces; a stronger tier only for the hardest piece or final check.

`Switch` when the remaining main task needs a different capability, or repeated
failures with adequate evidence make a bounded delegation insufficient. Change
only a supported session control within authorized scope and absent a conflicting
explicit selection. Explain unavailable choices and offer a conditional replacement.
When a manual switch is needed, prepare a handoff. Preserve persistent defaults and verify any reported switch.

## Native controls and result

ChatGPT invokes `@model-optimizer-lite`. Select the model name above the slider to fix a model, or open Advanced under Work's Power slider.
Codex invokes `$model-optimizer-lite`. Use app controls or CLI `/model`. Give CLI flags only on request in a terminal. For `codex exec` and `codex review` on CLI 0.180.0+, set effort with `--effort`, not the deprecated `-c` override.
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
