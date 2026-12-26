# Upstream research

## December 25 benchmark review

BullshitBench V2 published its first results for Opus 5.6 and Sonnet 5.6 on December 24.
The rule for challenging a plan or premise still puts Gemini 4 Neon at `xhigh` first. It
now names Opus 5.6 and Sonnet 5.6 for people who don't have Neon. The other rules are
unchanged.

| Compared with Neon at `xhigh` | Clear pushback | Only Neon clearly pushed back | Only this model did | p |
| --- | ---: | ---: | ---: | ---: |
| Sonnet 5.6 at `max` | 74% | 13 | 3 | 0.021 |
| Opus 5.6 at `low` | 72% | 16 | 4 | 0.012 |
| Opus 5.6 at `max` | 70% | 16 | 2 | 0.001 |
| Sonnet 5.6 at `low` | 68% | 19 | 3 | 0.001 |

- **Neon stays first.** It scored 84%. Its leads over Sonnet at `max` and Opus at `low`
  are under the 14-point rule of thumb, but that rule assumes unrelated samples. Every
  model answers the same 100 questions, so the table compares them question by question.
  An answer is clear pushback when the judges' average score is 1.5 or more. The p
  values are from an exact McNemar test, not adjusted for several comparisons.
- **Most of the gap is partial challenges.** On most questions that only Neon clearly
  challenged, the other model flagged a problem but still engaged with the premise: 10 of
  13 for Sonnet at `max` and 14 of 16 for Opus at `low`. No clear difference showed in
  how often they accept nonsense.
- **How firm the leads are.** Each question was asked once and scored by three judges,
  with a few votes missing. With any one judge left out, Neon still scores above all four
  settings. Whether the leads stay under p = 0.05 depends on the pass mark for the other
  two judges. If they must average 1.5, some leads over Opus go above it, to 0.42 at
  most. If both must give the top score, only the lead over Sonnet at `max` does, at
  0.057.
- **Opus or Sonnet, at any effort.** The four settings could not be separated from each
  other, from Fable 5.2 at `max`, or from Neon at `low`. All four were clearly ahead of
  GPT-6.1 Terra, GPT-6.2 Sol, and GPT-6.3 Astra at both efforts tested.
- **Only recommended models are compared.** Counting refusals as not pushing back, nine
  results from other models scored above Neon at `xhigh`. Six are from older Claude
  models: Opus 4.8 (95% and 94%), Sonnet 4.6 (91% and 89%), Opus 4.5 (90%), and Opus 4.6
  (87%). The others are Qwen3.8 Max (95%), Qwen4 Max (90%), and Gemini 4 Hydrogen (90%).
  The skill does not recommend those models, so the rule does not cover them.

`bullshitbench-v2` content hash:
`8dd133cbcf1e2cb1744ee4d186d81e5f5d3aeba806b90d5d9bc9a138feebc959`. The per-question
results are the `viewer_rows` file with SHA-256
`37eca38446ef7792ec072253cf1b82471324fe984ddb36abefe7048029325756`.
[BullshitBench](https://github.com/petergpt/bullshit-benchmark)

## December 25 baseline update

A check on December 25 found a wording change in one of the eight baseline sources.
The skill's guidance is unchanged. OpenAI's changelog page replaced its notes for Codex
CLI 0.154.0 with a link to GitHub and added no entries. The skill does not use anything
from that release. This page has removed or restored old Codex CLI notes in each of the
last four checks. The snapshot now matches it.

No model was added or retired in the eight sources. Codex CLI 0.180.0 is still the
latest stable release, and its bundled model catalog matches the newest 0.181.0 alpha.
OpenAI's API changelog, API deprecations, and ChatGPT release notes, and Anthropic's
deprecations page, are the same as on December 24.

Google's Antigravity page reworded its Orchestrator notes, which the skill does not
cover. It still offers Opus 5.5 and Sonnet 5.5 rather than 5.6. The live T3 Code catalog
offers every model the skill recommends, with the effort levels the skill describes.
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog) ·
[Codex releases](https://github.com/openai/codex/releases) ·
[Antigravity models](https://antigravity.google/docs/models/)

## December 25 checker update

The catalog checker now reads OpenAI's model release notes as an eighth baseline source,
`openai-release`. Its snapshot entry comes from the page captured for the December 24
review, and the live page still matched on December 25. The other seven entries are
unchanged. Comparing the December 23 and 24 captures, the new source reports that OpenAI
had retired GPT-5.6 Sol and Terra, including in Chat and Work. Of the other seven,
`openai-client` and `openai-changelog` had only an earlier notice for Codex, which did
not change when the retirement happened.
[OpenAI model release notes](https://help.openai.com/en/articles/9624314-model-release-notes)

## December 24 catalog refresh

OpenAI retired GPT-5.6 Sol and Terra on December 23, as planned. Its release notes say
Sol has left Chat, and Sol and Terra have left Work, for eligible paid users. In Codex
with ChatGPT sign-in, an affected thread switches on its next message if the account
can use the replacement: GPT-6.2 Sol for Sol, and GPT-6.1 Terra for Terra. In Chat, an
affected conversation uses the latest available model at the same thinking level.
Daybreak Blue keeps both models, and workspaces with UAE inference residency keep Terra
for now. GPT-5.6 Luna and the OpenAI API are not affected.

The skill described the Codex switch as upcoming and referred readers to OpenAI for the
Chat and Work plans. Its two retirement lines now describe the finished change, and the
`gpt-56-retirement-migration` case and its behavior row match. The live T3 Code Codex
route lists GPT-5.6 Luna but not Sol or Terra.
[OpenAI model release notes](https://help.openai.com/en/articles/9624314-model-release-notes) ·
[Choosing a model in ChatGPT](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt) ·
[Codex models](https://learn.chatgpt.com/docs/models#gpt-56-sol-and-terra-retirement)

The retirement notice is on OpenAI's help center, which is not one of the seven baseline
sources, so the checker did not report it. All seven were captured, and five matched the
December 23 snapshot. `openai-changelog` has no new entries. It again dropped older
notes, this time Codex CLI 0.150.1 through 0.153.4, and replaced the 0.150.0 notes with a
link to GitHub. `claude-changelog` added Claude Code 2.1.358, which only changes how auto
mode checks `rm` in Git Bash on Windows. Codex CLI 0.180.0 is still the latest stable
release.
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog) ·
[Claude Code changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)

Google's Antigravity page removed some minimum app and CLI versions. Its models and
thinking levels are the same, and it still offers Opus 5.5 and Sonnet 5.5 rather than 5.6.
The live T3 Code catalog offers every model the skill recommends, with the effort levels
the skill describes.
[Antigravity models](https://antigravity.google/docs/models/)

## December 23 catalog refresh

All seven baseline sources were captured. `openai-client`, `openai-api`,
`claude-models`, and `claude-config` matched the December 22 snapshot. No model was
added or retired in any of them.

`openai-changelog` has one new entry, Codex CLI 0.180.0. The page also restored the
notes for 0.150.0 through 0.155.1 that it had dropped by December 22. Version
0.180.0 adds `--effort` to `codex exec` and `codex review`, for local and cloud runs.
Codex had deprecated `-c` and `--config` in 0.175.0, and `codex exec --cloud` rejects
`-c model_reasoning_effort`. The skill now names `--effort` for these two commands.
The `--help` output of an installed 0.180.0 CLI shows the flag on both; the
interactive `codex` command does not have it. The bundled model catalog is the same
as in 0.179.0.
[Codex CLI 0.180.0](https://github.com/openai/codex/releases/tag/rust-v0.180.0) ·
[The `--effort` change](https://github.com/openai/codex/pull/68370) ·
[The `-c` deprecation](https://github.com/openai/codex/pull/65357) ·
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog)

`claude-changelog` added Claude Code 2.1.356 and 2.1.357, which list only "Bug fixes
and reliability improvements". `claude-release` added December 22 notes on resumable
messages, the Claude Tag API, and Enterprise cost reports. None of them affects the
choice of model or effort.
[Claude Code changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) ·
[Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview)

OpenAI still targets December 23 at 10 AM PT for retiring GPT-5.6 Sol and Terra. This
check ran before then, so the switch itself is unconfirmed. The skill's date and
replacement models match OpenAI's pages.
[OpenAI model release notes](https://help.openai.com/en/articles/9624314-model-release-notes)

Google's Antigravity page now lists High as Gemini Neon's default thinking level. It
listed Medium before. The live T3 Code route already used High, and the skill starts
from the route's own default, so its guidance is unchanged. The models and effort
options T3 Code offers for the skill's recommendations also match the December 22
review. Antigravity still offers Opus 5.5 and Sonnet 5.5 rather than 5.6.
[Antigravity models](https://antigravity.google/docs/models/)

## December 22 benchmark review

The skill now carries dated starting points for choosing effort and stepping up
a model. They come from Artificial Analysis's Intelligence Index v5.1 and Coding
Agent Index, read on December 22, and from the BullshitBench V2 results generated
on December 12.

- **Step up instead of maxing out.** This applies once a model has fallen short on
  the task; a request for more effort alone does not show that. Sonnet 5.6 at
  `low` beat Haiku 5.5 at `max`, and GPT-6.2 Sol at `low` beat GPT-6 Luna at
  `max`, on both Artificial Analysis indices. Opus 5.6 at `low` matched Sonnet 5.6
  at `max` on both, at a much lower cost per task.
- **Sol and Astra.** Sol's top settings matched GPT-6.3 Astra at `medium` on both
  indices. Sol's knowledge-work result (AA-Briefcase) kept rising up to `max`, but
  its coding result stopped rising at `xhigh`. Astra moved ahead from `high` on both
  indices. Astra at `low` fell well below `medium` on both, and challenged far fewer
  nonsense questions than at `max`.
- **Challenging a premise.** Gemini 4 Neon at `xhigh` was clearly ahead of the other
  recommended models with BullshitBench results. Sol scored lowest at top effort,
  though its gap to Astra and Terra was within the noise.
- **No change for Fable 5.2.** Opus 5.6 at `high` matched its best result on both
  indices at a much lower cost per task. The skill already reserves Fable for work
  where Opus falls short.

Opus 5.6 and Sonnet 5.6 have no BullshitBench results yet. Costs are API list
prices, not subscription usage. The two indices share some tests, so they are not
fully independent. Some Claude coding runs were finished by a fallback model after
a safety refusal.

CursorBench 4.1 and FrontierCode 2.0, also read on December 22, were used as a
second check. CursorBench supports every step-up pair: the Claude pairs match or
beat the smaller model for less per task, while Sol at `low` scores higher than Luna
at `max` for more. Both support raising Sol first. Sol at `max` is level with Astra
at `medium` on CursorBench and with Astra at `max` on FrontierCode, at a lower cost.
They differ from Artificial Analysis on one point: CursorBench shows a 3.5-point
gain for Sol coding at `max` over `xhigh`. v6.2.0 kept `xhigh` for
coding. After seeing both results, the maintainer chose `max` for coding too, from
v6.2.1. The README quotes the figures that support each rule.

`bullshitbench-v2` content hash:
`e5f980ede5035971e3b1d0bbfe8807e8012cc2c70c5a665c3d841b193f7d2aa1`.
[Intelligence Index](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index) ·
[Coding Agent Index](https://artificialanalysis.ai/agents/coding-agents) ·
[BullshitBench](https://github.com/petergpt/bullshit-benchmark) ·
[CursorBench](https://cursor.com/cursorbench) ·
[FrontierCode](https://cognition.com/frontiercode)

## December 22 baseline update

A later check on December 22 found wording changes in two baseline sources. The
skill's guidance is unchanged. OpenAI's changelog page removed its entries for
Codex CLI 0.151.0 through 0.153.4, 0.155.0, and 0.155.1, and replaced the 0.154.0
notes with a link to GitHub. It added no entries. Claude Code 2.1.355 lists only
"Bug fixes and reliability improvements". The snapshot now matches both pages.

No model was added or retired in the seven sources, and Codex CLI 0.179.0 is still
the latest stable release. Google's Antigravity page no longer shows the bare
`gemini-4-neon` ID but still lists Gemini Neon. The live T3 Code catalog offers
`gemini-4-neon` with the same effort options as before.
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog) ·
[Claude Code changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) ·
[Antigravity models](https://antigravity.google/docs/models/)

## December 22 catalog refresh

All seven baseline sources were captured. `openai-client` and
`openai-changelog` matched the December 21 snapshot. The other five reported
drift, four of them because Anthropic released Claude Opus 5.6 and Claude
Sonnet 5.6 on December 21.

Opus 5.6 (`claude-opus-5-6`) replaces Opus 5.5 as Anthropic's suggested starting
model, and Sonnet 5.6 (`claude-sonnet-5-6`) replaces Sonnet 5.5 in the current
lineup. Both keep the 5.5 prices and 1M context, support `low` through `max`,
and default to `medium` in Claude Code and on the API. Sonnet 5.5's API default
is still `high`. Both need Claude Code v2.1.354. That release moves Opus 5.5 and
Sonnet 5.5 picks saved to an account to 5.6, leaves model IDs in settings alone,
and does not carry over effort saved for 5.5. The skill therefore gives a full ID
for users who want to stay on 5.5.

Availability differs by route. Enterprise plans need an admin to enable the 5.6
models, and the Enterprise default stays on Opus 5.5. The Claude apps gateway
refuses them until an admin lists them. Amazon Bedrock's Mantle endpoint lacks
both, and the EU, Japan, and Australia have no 5.6 profile yet. Opus 5.6 also
requires 30-day data retention unless the organization is eligible for zero data
retention, which Opus 5.5 does not require. The skill keeps 5.5 as the choice for
those cases. Opus 5.5 and Sonnet 5.5 remain active, with retirement no sooner
than September 22 and September 28, 2027.
[Claude models](https://platform.claude.com/docs/en/models/overview) ·
[What's new in Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/whats-new-opus-5-6) ·
[What's new in Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/whats-new-sonnet-5-6) ·
[Claude Code model configuration](https://code.claude.com/docs/en/model-config) ·
[Claude Code changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) ·
[Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)

OpenAI's API catalog added GPT-6.2 Cyber (`gpt-6.2-cyber`), a Responses API model
for authorized security research that requires Daybreak Red and separate
approval. It is outside the skill's general routing table. The Work and Codex
lineup is unchanged, Codex CLI 0.179.0 is still the latest stable release, and
OpenAI still targets December 23 for the GPT-5.6 Sol and Terra retirement.
[GPT-6.2 Cyber](https://developers.openai.com/api/docs/models/gpt-6.2-cyber) ·
[OpenAI model release notes](https://help.openai.com/en/articles/9624314-model-release-notes)

The live T3 Code catalog listed Opus 5.6 and Sonnet 5.6 on its Claude routes,
both defaulting to `medium`. Antigravity still offered Opus 5.5 and Sonnet 5.5,
and Gemini 4 Neon was unchanged. Practitioner and benchmark evidence reviewed
earlier predates the 5.6 models and does not establish their performance.

## December 21 catalog refresh

All seven monitored baseline sources were captured. Four matched the December
18 snapshot (`openai-client`, `openai-api`, `claude-models`, and
`claude-changelog`), and three reported drift (`openai-changelog`,
`claude-config`, and `claude-release`). The recommended OpenAI, Claude, and
T3 Code / Antigravity model lineups and documented retirement schedules are
unchanged.

OpenAI's changelog now includes the December 14 update combining Chat and Work
in one ChatGPT conversation across Plus, Pro, and eligible self-serve Business
accounts (web, desktop, and mobile), with Enterprise rolling out in beta;
Codex remains separate in the ChatGPT desktop app. Combined chats start on
Instant and can switch to higher reasoning automatically across GPT-6.2 Sol
and GPT-6.3 Astra, with the higher level able to stay selected for follow-up
turns. Selecting the model name above the slider keeps a specific model fixed.
On ChatGPT Pro, `Pro` on the combined slider replaces Work's `Ultra` label,
while Codex still calls that level `Ultra`. Plus, Pro, and Business now share
a usage allowance across ChatGPT and Codex, with Instant text replies excluded
from that allowance. Codex CLI remains at stable release 0.179.0 (with
0.180.0-alpha prereleases on GitHub), and the December 23 GPT-5.6 Sol and
Terra transition remains scheduled.
[Chat and Work update](https://learn.chatgpt.com/docs/whats-new/chat-and-work) ·
[Choosing a model in ChatGPT](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt) ·
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog)

Claude Code remains at v2.1.353 in its changelog. Updated model configuration
documentation details `modelPicker` (`replaceBuiltInOptions` to hide older
versions of pinned Amazon Bedrock and Google Cloud Agent Platform models),
`CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST` precedence for embedded hosts (while
managed `availableModels` stays in force unless the host supplies its own),
`advisorModel` and `--advisor` allowlist behavior, and `/autocompact` saving
cloud-session auto-compact windows for `claude.ai` subscribers on v2.1.340+
(excluding project threads, scheduled tasks, and self-hosted sessions).
December 18 Claude Platform release notes cover beta images from MCP tools
(`mcp-client-2026-11-21`), TLS migration to P-384 keys (and a future TLS 1.3
requirement), and staged content scanning for git-synced organization plugins.
Sonnet 4.5 remains retired on Anthropic-operated platforms (deprecated on
Bedrock `bedrock-runtime`) and Opus 4.5 remains scheduled to retire on the
Claude API on January 22, 2027.
[Claude Code model configuration](https://code.claude.com/docs/en/model-config) ·
[Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview) ·
[Claude model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)

Probing Antigravity's public model catalog (`--probe antigravity-models`) and
inspecting the live T3 Code host catalog matched the December 18 review:
Codex exposed `gpt-6.3-astra` (default `medium`, with `persistent`), and
Antigravity exposed `gemini-4-neon` (default `high`, with `thought_level`
`low`, `medium`, `high`, and `xhigh`). Runtime inference and applied effort
for those routes remain unverified.
[Antigravity models](https://antigravity.google/docs/models/)

## December 18 catalog refresh

Theo's December 16 tier list favors GPT-6.3 Astra for substantive coding and
Gemini 4 Neon for performance targets that take several attempts and for
reviewing Astra's work. He still reaches for Fable 5.2 when agents get stuck.
His experience with GPT-6.2 Sol reviews suggests asking reviewers to supply
evidence, impact, and confidence before acting on findings. The skill uses
these observations as task-specific evidence alongside local results, user
choices, and provider access. Sol remains an option for scoped everyday work.
[Astra and Sol discussion](https://www.youtube.com/watch?v=B8VvqTBBnYE&t=250s) ·
[Neon for performance and review](https://www.youtube.com/watch?v=B8VvqTBBnYE&t=1345s) ·
[Fable for stalled work](https://www.youtube.com/watch?v=B8VvqTBBnYE&t=1732s)

The inspected T3 Code host offered `gpt-6.3-astra` through Codex and
`gemini-4-neon` through Antigravity. The Codex route listed Medium as Astra's
default and exposed Persistent. The Antigravity route listed High as Neon's
default and exposed `low`, `medium`, `high`, and `xhigh` via `thought_level`.
Google documents Medium as the Antigravity model picker's Neon default. Use
the executing route's controls and preserve explicit effort. This was a live
catalog inspection. Runtime inference and applied effort for these routes
remain unverified. [T3 Code](https://t3.codes/) ·
[Antigravity models](https://antigravity.google/docs/models/)

The recommended OpenAI and Claude provider lineups match the December 14
review. OpenAI now suggests Light for a quick Astra pass. In Work's Power
slider, a model range can let the slider change both the model and effort.
Select a specific model in the picker when it needs to stay fixed. Claude Code
v2.1.352 shows models offered by a Claude apps gateway and fixes alias fallback
when a gateway refuses a newer model. Verify the active model and effort after
resume or fallback. The release-cut baseline includes Codex CLI 0.179.0 and
Claude Code 2.1.353. The latter adds Opus 4.1 retirement warnings for Bedrock
and Vertex. [OpenAI client catalog](https://learn.chatgpt.com/docs/models) ·
[OpenAI API catalog](https://developers.openai.com/api/docs/models) ·
[Codex CLI release](https://github.com/openai/codex/releases/tag/rust-v0.179.0) ·
[Claude model overview](https://platform.claude.com/docs/en/models/overview) ·
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)

## December 14 catalog refresh

OpenAI began rolling out GPT-6.3 Astra on December 11. Use
`gpt-6.3-astra` for demanding work where the Work or Codex picker offers it,
and GPT-6.2 Sol for everyday work. Codex defaults to 272K context for Astra
and 500K for Sol. With ChatGPT sign-in, Astra requires Codex CLI 0.177.1 or
later. CLI 0.177.3 made Astra the bundled catalog default and added it on
Bedrock and Vertex AI. Persistent reasoning options are hidden on both of
those provider routes, and Fast mode is hidden on Vertex AI. Actual model
and effort access depend on the executing route and workspace.
[Astra announcement](https://learn.chatgpt.com/docs/whats-new/gpt-63-astra),
[OpenAI client catalog](https://learn.chatgpt.com/docs/models),
[Codex changelog](https://learn.chatgpt.com/docs/changelog).

Work can update a saved or reopened GPT-6 Astra or GPT-6.2 Astra selection
to 6.3 during rollout. Recheck the active model and effort when resuming a
thread with a pinned choice. The catalog still lists GPT-6.2 Astra and
GPT-6.1 Sol as additional models. Chat has its own picker, including GPT-6 Pro
for eligible accounts. Free and Go in Chat default to GPT-6 Luna. The
December 23 transition for GPT-5.6 Sol and Terra remains scheduled with the
previously documented exceptions.
[Chat and Work model picker](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt),
[OpenAI model release notes](https://help.openai.com/en/articles/9624314-model-release-notes).

The Astra API reference lists a 1.05M context window and fixed effort
`low` through `max`. Its beta persistent reasoning uses the Responses API
with fixed effort omitted. Where Codex exposes Persistent mode, the mode fixes
effort while active. The skill uses the executing client's controls and
preserves an explicit effort selection.
[Astra API reference](https://developers.openai.com/api/docs/models/gpt-6.3-astra),
[Codex Persistent mode](https://learn.chatgpt.com/docs/long-running-work).

Anthropic's recommended model lineup and documented retirement dates match
the December 7 review. Claude Code v2.1.340 added managed effort locking.
Version 2.1.345 fixed some picker and gateway resume issues, and v2.1.346
fixed enforcement of low and medium organization caps for auto, unset, and
numeric effort. Verify the applied model and effort after a resume or
provider change. The recent Claude Platform release notes cover platform
features that do not change the recommended Claude Code model lineup.
[Claude model overview](https://platform.claude.com/docs/en/models/overview),
[Claude model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations),
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md),
[Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview).

All seven monitored sources were captured. The checker now keeps the model
slug from OpenAI catalog cards. The previous extraction reported a lost
mention for GPT-6.1 Sol and GPT-6.2 Astra even though both cards were present
in the captured page. A regression test covers a model listed only in a card.

## December 7 catalog refresh

The recommended Work/Codex and Claude model lineups match the November 24
review. On December 2, Codex hid GPT-5.6 Sol and Terra from most users' model
pickers. Existing affected threads switch on their next message starting
December 23. Sol moves to GPT-6.2 Sol, and Terra moves to GPT-6.1 Terra. OpenAI
also targets December 23 for retiring 5.6 Sol in Chat and 5.6 Sol and Terra in
Work. GPT-5.6 Luna remains in Work and Codex. OpenAI lists exceptions for Sol
through Daybreak Blue and for Terra in workspaces with UAE inference residency.
Both models still have OpenAI API model pages. Verify access for the executing
route. [Codex catalog](https://learn.chatgpt.com/docs/models#gpt-56-sol-and-terra-retirement),
[OpenAI release notes](https://help.openai.com/en/articles/9624314-model-release-notes),
[Sol API model](https://developers.openai.com/api/docs/models/gpt-5.6-sol),
[Terra API model](https://developers.openai.com/api/docs/models/gpt-5.6-terra).

Claude Sonnet 4.5 retired on Anthropic-operated platforms on November 30. It
remains deprecated on Amazon Bedrock's `bedrock-runtime` route. Claude Code
v2.1.332 moves the `sonnet` alias to Sonnet 5.5 on Google Cloud's Agent Platform
and Microsoft Foundry. Amazon Bedrock's `bedrock-runtime` alias still points to
Sonnet 4.5. Opus 4.5 remains scheduled to retire on January 22, 2027 on the
Claude API. Claude Code v2.1.336 hides retired models from `/model` except the
model in use. [Anthropic model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations),
[Claude Code aliases](https://code.claude.com/docs/en/model-config#model-aliases),
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

Claude Code v2.1.334 introduced an `auto` compaction window near 400K for
current native 1M models. The model's context limit is still 1M where supported.
The effective compaction window can be longer depending on the session, such
as for scheduled or self-hosted runs. `/autocompact` displays the active setting.
[Claude Code compaction guidance](https://code.claude.com/docs/en/model-config#compaction-near-400k-on-a-1m-model).

The reviewed snapshot covers all seven monitored sources. At release cut,
OpenAI's changelog added historical CLI entries. Claude Code v2.1.339 added
Haiku 5.5 to the `/model` picker on Bedrock, Vertex, and Foundry. Check account
access and alias resolution separately. The drift checker now recognizes
Terra display names even when a retirement notice omits the model ID.
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog),
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

## November 24 catalog refresh

OpenAI added GPT-6.2 Sol and GPT-6.2 Astra to ChatGPT Work and Codex on
November 17. The skill recommends Sol for everyday work and Astra for more
demanding projects. GPT-6 Luna and GPT-6.1 Terra still cover focused tasks and
visual work, respectively. GPT-6.1 Sol and GPT-6 Astra remain options where
visible. Codex CLI requires 0.166.0 or later for GPT-6.2. Version 0.171.0 added
both models to its catalog and made Sol the default catalog selection. Check
actual access in the client. [OpenAI client models](https://learn.chatgpt.com/docs/models#recommended-models),
[Work and Codex availability](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex),
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog).

Codex defaults to 500K context for GPT-6.2 Sol and 272K for GPT-6.2 Astra.
The API catalog lists 1.05M context and `low` through `max` effort for each.
ChatGPT Work defaults to GPT-6.2 Sol at Light on supported consumer plans
and Medium in enabled Enterprise workspaces. Work's Power slider exposes
specific model and effort choices under Advanced. Chat's separate roll-out
uses GPT-6.2 for Instant and Thinking where available, while eligible Chat
users can still choose GPT-6 Pro. [OpenAI client models](https://learn.chatgpt.com/docs/models),
[OpenAI API models](https://developers.openai.com/api/docs/models),
[Chat model picker](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt).

Anthropic's model overview matches the November 15 capture. The Claude API
retires Sonnet 4.5 on November 30, 2026 and Opus 4.5 on January 22, 2027.
Anthropic recommends Sonnet 5.5 and Opus 5.5 respectively. Other providers
have their own schedules. Claude Code documents exceptions to retaining a
saved model on resume, including provider-specific deployment IDs, retirement,
and workspace model restrictions. The skill now calls for rechecking the
model and effort on resume. Claude Code v2.1.329 also fixes ignored Agent
effort on named teammates. [Claude API deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations),
[Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview),
[Claude Code controls](https://code.claude.com/docs/en/model-config),
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

The reviewed snapshot covers all seven monitored sources. Raw captures stay
outside the repository. Historical evaluations retain their recorded skill
snapshots.

## November 15 catalog refresh

Reviewed all seven monitored sources on November 15, 2026, using the
America/New_York date. The recommended lineup is unchanged: GPT-6 Luna,
GPT-6.1 Sol, GPT-6.1 Terra, and GPT-6 Astra for their documented Work/Codex
clients; Claude Haiku 5.5, Sonnet 5.5, Opus 5.5, and Fable 5.2. The OpenAI
client catalog matches the November 10 capture. The API overview changed
capitalization and the display name of GPT-6 Cyber without changing model IDs.
Sources: [OpenAI client models](https://learn.chatgpt.com/docs/models),
[OpenAI API models](https://developers.openai.com/api/docs/models), and
[Claude models](https://platform.claude.com/docs/en/models/overview).

Anthropic redesigned its model overview, replacing "Compare models" with
"Latest models" and adding an "All models" table. Older-model mentions added
by that table do not establish new releases or client access. Current API
defaults remain High for Fable 5.2 and Sonnet 5.5, and Medium for Opus 5.5 and
Haiku 5.5. Claude Code defaults to Medium for all four. Fable's Bedrock ID
now includes the `global.anthropic.` prefix; the skill retains the Anthropic
ID and checks the executing provider. Sources:
[Claude models](https://platform.claude.com/docs/en/models/overview) and
[Claude controls](https://code.claude.com/docs/en/model-config).

Claude Code v2.1.323 changed the assumed context window for unrecognized
model IDs from 200K to 1M. That assumption does not establish the gateway or
server's actual limit, so the skill now calls for checking it. The model
configuration documentation describes context overrides for unrecognized
`claude-` IDs from v2.1.324; IDs with `[1m]` and recognized IDs have different
conditions. This refresh does not change persistent settings. Sources:
[Claude context controls](https://code.claude.com/docs/en/model-config) and
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

The Claude Code changelog now includes v2.1.325, with fixes for subagents
being moved off their own model and sizing reads with the parent's model.
Recent fixes also distinguish child effort from parent effort and show
environment overrides in the effort picker. Interactive model-substitution
warnings cover top-level subagents and do not report teammate fallback.
The skill retains its checks of observed identity and applied effort.
Sources: [Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md)
and [Claude controls](https://code.claude.com/docs/en/model-config).

Codex CLI 0.169.0 adds provider configuration and documents listing models
for a configured provider without changing the default. Existing chats keep
their saved provider when the default for new chats changes. Claude's
November 12 release notes introduce self-hosted Managed Agents with access
by request. Neither update establishes a configured cross-provider tool for
this skill. Sources: [OpenAI changelog](https://learn.chatgpt.com/docs/changelog)
and [Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview).

The checker now validates Claude's overview using the model table's
"Claude API ID" label, which exists in both reviewed layouts. It also
recognizes Markdown tags without letting `<<EOF` consume later changelog
entries. That bug initially hid the Fable 5.2 announcement. Regression cases
cover both overview layouts, incomplete pages, heredocs, and multiline
components with model names in image attributes. Main-content and model-mention
checks remain required.

The skill, README, and reviewed snapshot now date to November 15. Raw source
captures and local reports remain outside the repository. Historical
evaluations retain their recorded skill snapshots.

All 33 repository tests, both skill validators, and `git diff --check` passed.
The reviewed baseline matches all seven saved source captures. Prose assessment
of the local revision based on `da622c3` covered an unknown gateway ID backed
by a 200K server, an explicit older Fable choice, native Medium versus API High
for Fable 5.2, and a child whose reported model differs from its requested
model. The guidance preserves choices, verifies route limits, and distinguishes
requested from observed settings. These are scenario assessments; fresh-context
native evaluations, client discovery, and live model execution were not run.

## November 10 catalog refresh

Reviewed all seven monitored sources on November 10, 2026, using the
America/New_York date. Claude Fable 5.2 launched November 9 and replaces
Fable 5.1 as the recommended Fable tier. The skill uses the full ID
`claude-fable-5-2` for demanding reasoning and long tasks where Opus at higher
effort falls short. Haiku 5.5, Sonnet 5.5, and Opus 5.5 remain current. Sources:
[Claude models](https://platform.claude.com/docs/en/models/overview) and
[November 9 release notes](https://platform.claude.com/docs/en/release-notes/overview).

Fable 5.2 requires Claude Code v2.1.321+ and defaults to Medium effort there,
alongside Opus, Sonnet, and Haiku 5.5. Fable 5.1 still defaults to High and
requires v2.1.257+; its removal from the model overview does not establish
retirement. Explicit older choices remain fixed when available. Sources:
[Claude controls](https://code.claude.com/docs/en/model-config) and
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

In current Claude Code, `fable` resolves to Fable 5.2 except in Claude apps
gateway sessions, where it still resolves to Fable 5 unless overridden.
From v2.1.321, `best` resolves to the same model as `opus`. Some saved Fable
5.1 user selections also move to `fable` on supported subscription plans;
organization settings can delay that move, while Console accounts,
third-party providers, and project, local, or managed settings retain their
explicit ID. The skill checks aliases against the executing route and
rechecks model and effort after client upgrades. It does not migrate saved
choices or persistent settings. Source:
[Claude model aliases and Fable controls](https://code.claude.com/docs/en/model-config).

Claude Code v2.1.317 changed children on another model to use that model's
saved or default effort. Session effort still transfers to a child on the
same model when no child effort overrides it. Explicit child effort,
environment settings, and policy caps can take precedence. The skill now
calls out this inheritance limit and retains its handoff when required
effort cannot be applied. Source:
[Claude effort controls](https://code.claude.com/docs/en/model-config) and
[v2.1.317 changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

Fable 5.2 has a 1M API context window, supports fast mode, and changes API
thinking-block, prefix-check, computer-use, and advisor compatibility. These
API details do not prove native client behavior or a configured delegation
route. Specialized Mythos availability and API implementation changes remain
outside the default client-routing table. Source:
[Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview).

The OpenAI client catalog matches the October 28 snapshot exactly. Its current
choices remain GPT-6 Luna, GPT-6.1 Sol, GPT-6.1 Terra, and GPT-6 Astra. The API
catalog now links older models from a separate full catalog; removed overview
mentions do not establish retirement. GPT-6-Cyber and newer image models are
specialized API additions and do not establish general Work/Codex access.
Sources: [OpenAI client models](https://learn.chatgpt.com/docs/models) and
[OpenAI API models](https://developers.openai.com/api/docs/models).

The OpenAI changelog now includes Codex CLI 0.167.1. Claude Code's changelog
includes v2.1.322 and fixes since the prior review. The remaining changes do
not alter the recommended general-purpose model tiers. Sources:
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog) and
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

The skill, README, and reviewed seven-source snapshot now date to November 10.
Raw captures remain outside the repository. Release and installation settings
are unchanged, and earlier evaluation fixtures retain their recorded scenarios.

All 29 repository tests, both skill validators, and `git diff --check` passed.
The reviewed baseline matches all seven saved source captures. Prose assessment
of the local revision based on `ff3cfa4` covered preserving an explicit Fable
5.1 choice, unavailable Fable 5.2, the gateway alias exception, Medium as the
new native default while preserving explicit High, and child effort when the
model changes. These are scenario assessments; fresh-context native evaluations,
client discovery, and live model execution were not run for this revision.

## October 28 catalog refresh

Reviewed all seven monitored sources on October 28, 2026. The recommended
model lineup is unchanged: GPT-6 Luna, GPT-6.1 Sol, GPT-6.1 Terra, and GPT-6
Astra for their documented Work/Codex clients; Claude Haiku 5.5, Sonnet 5.5,
Opus 5.5, and Fable 5.1. None of the sources added or removed model mentions,
and the OpenAI API catalog matches the October 26 snapshot exactly. Sources:
[OpenAI client models](https://learn.chatgpt.com/docs/models),
[OpenAI API models](https://developers.openai.com/api/docs/models), and
[Claude models](https://platform.claude.com/docs/en/models/overview).

The OpenAI client catalog now states that GPT-6.1 Sol defaults to a 500,000-token
context window in Work and Codex. The skill records that client default and
requires checking the executing route's limit. Sol's 1.05M API context window
does not establish a client's context limit. Source:
[GPT-6.1 Sol client guidance](https://learn.chatgpt.com/docs/models#gpt-61-sol).

Claude Code's header shows selected effort even while the current turn still
uses the previous level. After terminal `/effort` confirms a change, the next
user message uses it. A queued message reaches Claude after current tool calls
finish or, at the latest, when the turn ends. The skill distinguishes selection
from applied effort and does not claim that picking a level changes work
already in progress. Claude Code v2.1.312 also fixes the spinner, OpenTelemetry,
and transcripts reporting a newly selected effort before it applies. Sources:
[Claude controls](https://code.claude.com/docs/en/model-config) and
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

`CLAUDE_CODE_EFFORT_LEVEL=auto` or `unset` requests no effort parameter, so the
API default applies when Claude Code sends none. This matters for Sonnet 5.5:
the API default is High, while Claude Code's native default remains Medium.
In `/effort status` v2.1.304+, plain `auto` confirms none is sent;
`auto (currently <level>)` means a level is sent, potentially because a
`maxEffortLevel` cap applies. Older versions could report the latter while
sending no level. The skill explains these distinctions without instructing
users to change persistent settings. Source:
[Claude effort controls](https://code.claude.com/docs/en/model-config).

Claude Code v2.1.311+ can raise a turn to `xhigh` when `ultrathink` is typed in
an eligible terminal prompt; rainbow rendering indicates eligibility. Model,
provider, environment selection, and effort caps still matter. Ordinary
"think harder" prose and child prompts do not guarantee runtime effort. The
skill retains its supported-child-control requirement rather than treating
this terminal keyword as a general delegation mechanism. Source:
[Claude ultrathink controls](https://code.claude.com/docs/en/model-config).

Codex CLI 0.165.0 adds Terra to catalogs, enables mid-conversation effort changes
for supported models, and adds a Google Cloud Vertex provider. These features
do not establish account access or a configured cross-provider execution route.
Claude's model overview and platform notes otherwise changed reference content
and formatting without changing the recommended lineup. Sources:
[OpenAI changelog](https://learn.chatgpt.com/docs/changelog) and
[Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview).

The skill and reviewed seven-source snapshot now date to October 28. Raw
captures remain outside the repository. This refresh does not change release,
installation, or account settings.

All 29 repository tests, both skill validators, and `git diff --check` passed.
The reviewed baseline matches all seven saved captures. Prose assessment of
the local revision based on `e56ac8b` covered Sol's client versus API context,
Sonnet's native versus API effort default, capped `auto` status, and effort
selected during an active turn. Those cases preserve explicit choices and
avoid claiming an applied setting from selection alone. These were scenario
assessments; fresh-context native evaluations, client discovery, and live
model execution were not run for this revision.

## October 26 catalog refresh

An installation review also compared native and configured gateway catalogs.
These routes can expose different models. A listing does not prove inference
or effort support. The skill now explicitly uses the active client's visible
catalog and the host's live provider/model catalog for children. This keeps
catalog guidance conditional on the route that will execute the task.

Reviewed all seven monitored sources on October 26, 2026. OpenAI added
GPT-6.1 Terra, `gpt-6.1-terra`, to its client and API catalogs. The skill now
includes it for writing, visual reasoning, and precise computer use alongside
Sol for implementation, Astra for demanding workflows, and Luna for focused
tasks. Terra does not replace an explicit model choice. Sources:
[OpenAI client models](https://learn.chatgpt.com/docs/models),
[OpenAI API models](https://developers.openai.com/api/docs/models), and
[October 26 launch](https://learn.chatgpt.com/docs/changelog).

The client catalog lists Terra for Work and Codex in the desktop app and for
Codex CLI, requiring CLI 0.159.0 or later. Its model card does not list the IDE
extension. The skill names the documented clients and still requires visible
account access before recommending execution. The launch excludes Chat and
UAE inference residency; Enterprise access depends on workspace controls.
Product installation support remains the local clients in the delivery contract.

Terra's API supports `none`, `low`, `medium`, `high`, `xhigh`, and `max`
reasoning effort, defaulting to `medium`. Tool calling requires the Responses
API. The skill distinguishes this API range from the controls exposed by an app,
without assuming that an API setting appears in every client. Sources:
[Terra model page](https://developers.openai.com/api/docs/models/gpt-6.1-terra)
and [GPT-6 guide](https://developers.openai.com/api/docs/guides/latest-model#gpt-61-terra).

The client catalog no longer says GPT-5.6 Sol/Terra/Luna remain available during
rollout. Those removed mentions do not establish retirement; older choices now
require visible access. GPT-6 Sol remains in the API catalog. The October 20
GPT-5.5 retirement correction and API-key exception remain intact.

Claude's current choices remain Haiku 5.5, Sonnet 5.5, Opus 5.5, and Fable 5.1.
Claude Code's effort defaults and model minimum versions are unchanged. The
latest changelog includes v2.1.311; platform updates include the October 21 API
version and SDK releases and October 22 availability on Claude Models on Google
Cloud, Anthropic managed. These updates add no model recommendation and do not
establish a configured execution route. Sources:
[Claude models](https://platform.claude.com/docs/en/models/overview),
[Claude controls](https://code.claude.com/docs/en/model-config),
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md),
and [platform release notes](https://platform.claude.com/docs/en/release-notes/overview).

The skill and reviewed seven-source snapshot now date to October 26. Earlier
local edits and dated research notes are preserved. Raw captures remain outside
the repository. This refresh does not change release or installation settings.

All 29 repository tests, both skill validators, and `git diff --check` passed.
The reviewed baseline matches all seven saved source captures. Prose assessment
covered Terra's task fit, Chat availability, CLI version requirement, API versus
app effort controls, and explicit selections. Fresh-context native evaluations,
client discovery, and actual Terra execution were not run for this revision.

## October 20 catalog refresh

Reviewed all seven monitored sources on October 20, 2026. The current model
lineup is unchanged: GPT-6 Luna, GPT-6.1 Sol, and GPT-6 Astra for Work/Codex;
Claude Haiku 5.5, Sonnet 5.5, Opus 5.5, and Fable 5.1. The OpenAI API catalog
matches the previous snapshot exactly. GPT-6 Sol and the GPT-5.6
Sol/Terra/Luna models remain conditional client choices during rollout. There
is no documented GPT-6 Terra tier. Sources:
[OpenAI client models](https://learn.chatgpt.com/docs/models),
[OpenAI API models](https://developers.openai.com/api/docs/models), and
[Claude models](https://platform.claude.com/docs/en/models/overview).

The current OpenAI client catalog scopes GPT-5.5's October 14 retirement to
Codex with ChatGPT sign-in. The skill now records that retirement as completed
and explicitly preserves OpenAI API and API-key Codex availability. This replaces
the broader Chat/Work retirement wording in the October 8 guidance. It does not
establish availability in Chat or every account. For an unavailable explicit
choice, offer a replacement only after checking the session's catalog. Source:
[GPT-5.5 retirement](https://learn.chatgpt.com/docs/models#gpt-55-retirement).

Claude Code still defaults Opus, Sonnet, and Haiku 5.5 to Medium, with Fable 5.1
at High; the Claude API's Sonnet 5.5 default is High. Managed effort caps can
lower the applied setting, including in background agents. The skill now checks
effort eligibility alongside model eligibility and rechecks both after host
fallback. Claude Code v2.1.304 fixed guessed effort indicators when no level was
sent; v2.1.305 fixed reports naming a child's requested model after fallback.
Requested settings remain distinct from observed execution. Sources:
[Claude controls](https://code.claude.com/docs/en/model-config) and
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

The remaining source changes do not add a recommended model. Codex CLI 0.163.0
adds controls and fixes. Claude's October 15 Models API update reports
`thinking.types.between_tools`; Opus 5.5 API fast mode is now out of research
preview. Neither establishes a client's controls or an account's access. The
skill keeps its current client-specific effort defaults and bounded delegation
rules. Sources: [OpenAI changelog](https://learn.chatgpt.com/docs/changelog) and
[Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview).

The reviewed snapshot and installed skill guidance now both date to October 20.
Raw captures and local reports remain outside the repository. This is a local
catalog refresh; it does not publish a release or update installed client copies.

All 29 repository tests, both skill validators, and `git diff --check` passed.
The new baseline matches all seven saved source captures. Prose review covered
unavailable choices, explicit model/effort selections, stale catalogs, and host
fallback. These are scenario assessments; fresh-context native evaluations and
client discovery checks were not rerun for this revision.

## October 8 catalog refresh

The seven-source catalog check found no changes to OpenAI's client or API model
lineup. The current choices remain GPT-6 Luna, GPT-6.1 Sol, and GPT-6 Astra,
subject to account and client availability. The changelog includes newer client
fixes. GPT-5.5 retires from ChatGPT Chat, Work, and Codex on October 14; API access
is unaffected. Sources: [client models](https://learn.chatgpt.com/docs/models),
[API models](https://developers.openai.com/api/docs/models), and
[changelog](https://learn.chatgpt.com/docs/changelog).

Claude Haiku 5.5 launched October 7 with adaptive thinking and effort support.
It is the current Haiku tier for classification, extraction, and routing.
Its API has a 1M context window and higher rates for prompts over 100K tokens.
Keep Haiku 4.5 conditional without transferring Haiku 5.5's effort support to it.
Sources: [Haiku 5.5](https://platform.claude.com/docs/en/models/haiku-5-5/overview)
and [platform release notes](https://platform.claude.com/docs/en/release-notes/overview).

Claude Code v2.1.293 adds Haiku 5.5 and updates the Anthropic API `haiku` alias.
Its default effort is Medium, as with Opus 5.5 and Sonnet 5.5 in Claude Code.
The Claude API's Sonnet default is High, so provider defaults remain distinct.
Claude Code v2.1.292 adds Agent `effort`; use that parameter only when the host
exposes it and the model supports it. Older or restricted hosts still require
a handoff when mandatory child effort cannot be applied. Sources:
[model configuration](https://code.claude.com/docs/en/model-config),
[model overview](https://platform.claude.com/docs/en/models/overview), and
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md).

The reviewed catalog baseline and skill guidance now both date to October 8.
This local refresh preserves the unreleased bounded-delegation behavior and
explicit selections; it does not install client updates or change account settings.

## October 5 research

Checked on October 5, 2026. These notes are maintainer material. The installed
skill contains its own guidance and does not depend on this file.

The review covered Anthropic's current model and skills documentation, the
Claude Code changelog through v2.1.289, and OpenAI's current ChatGPT/Codex skill
documentation and changelog through Codex CLI 0.160.1. Model availability still
depends on the account, client, provider, and controls exposed in the session.

| Finding | Decision for Model Optimizer Lite | Source |
| --- | --- | --- |
| Claude Code's model picker saves a default with Enter and uses `s` for this session only. The effort picker supports `s` from v2.1.257. | Recommend the session-only action for a single task; preserve explicit choices. | [Model configuration](https://code.claude.com/docs/en/model-config) |
| Sonnet 5.5 needs Claude Code v2.1.284+, Opus 5.5 v2.1.280+, and Fable 5.1 v2.1.257+. | State minimum client versions alongside catalog guidance without implying account access. | [Model configuration](https://code.claude.com/docs/en/model-config) |
| Ultracode became a separate workflow toggle at any supported effort in v2.1.284. | Distinguish it from effort and OpenAI Ultra. | [Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) |
| Skill frontmatter can override model, effort, tool access, hooks, or execution context. | Reject these runtime settings in repository validation so the skill remains advisory. | [Claude Code skills](https://code.claude.com/docs/en/skills) |
| Claude Code v2.1.287 fixed context loss when switching between Opus 5.5 and Sonnet 5.5, and clarified that a leading skill invocation runs directly. | Put direct invocations first; continue considering context when recommending a switch. | [Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) |
| Codex caps its initial skill list at 2% of context, or 8,000 characters when context size is unknown. Descriptions can be shortened. | Lead with model-choice intent and exclude ordinary coding or research triggers. | [Build skills](https://learn.chatgpt.com/docs/build-skills) |
| OpenAI documents `.agents/skills` discovery, automatic edit detection, and separate entries for duplicate names. | Correct the old migration-only label for `.agents`; verify the actual installed location and invocation. | [Build skills](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code watches local skills, but a newly created top-level skills directory needs `/reload-skills`. Cowork and cloud sessions use account skills instead of local user files. | Document local reload behavior; keep supported delivery limited to the existing local clients. | [Claude Code skills](https://code.claude.com/docs/en/skills) |
| Codex CLI 0.160.0 stopped mixing unsupported bundled models into explicit provider catalogs and stopped reusing stale entries after refresh failure. | Continue treating the visible catalog as authoritative; disclose failed or unavailable discovery. | [ChatGPT & Codex changelog](https://learn.chatgpt.com/docs/changelog) |
| Sonnet 4.5 was deprecated on September 30, with API retirement scheduled for November 30. | Recommend current supported choices; keep API retirement separate from client availability. | [Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview) |

## Evaluation opportunity

Claude Code added `claude plugin eval` in v2.1.269. Its native runner can compare
with-skill and without-skill results. Anthropic recommends measuring discovery
and response quality separately in fresh sessions. The restored
[behavior cases](../tests/behavior-cases.md) cover both.

The next useful check is a native evaluation of those cases in an isolated
maintainer workspace. Local v2.1.289 help confirms that the runner accepts
skills-directory targets, writes JSON and HTML reports, supports a cost ceiling,
and offers `--no-publish` to keep reports local. Use that flag to respect the
repository's publication boundary. Keep evaluation fixtures outside the
installed skill, and record the actual model and client version.

Sources: [Claude Code skills](https://code.claude.com/docs/en/skills),
[Claude Code changelog](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md),
and local `claude plugin eval --help` on v2.1.289.

The October 6 follow-up executed the native comparisons, calibrated the judge,
and repeated the affected cases after two guidance corrections. See the
[evaluation results](EVALUATION.md) for counts, evidence, and limitations.
Discovery in every supported client remains unverified.

## Catalog monitoring

The October 6 [catalog drift checker](CATALOG-CHECK.md) records a separate
maintainer snapshot of seven public sources. It flags model mentions and
documentation changes for review, including retirement, effort, client-version,
and skill-control guidance. The initial Claude Code changelog capture includes
v2.1.291. Snapshot capture does not change the installed skill's dated catalog
guidance or establish model availability.
