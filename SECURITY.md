# Security policy

Model Optimizer Lite is an instruction-only skill. It has no executable helper,
network client, hook, background process, or stored credentials.

## Execution boundaries

The skill does not expand the host's permissions or authorize work beyond the
user's request:

- Model-choice questions authorize advice and handoffs only.
- During an active authorized task, the skill may use an already-exposed host
  tool for one bounded subagent delegation: read-only by default, or within an
  explicit non-overlapping file scope for authorized edits, with no recursive
  delegation, automatic retries, or silent provider fallback. It runs several at
  once only when the user asks for parallel agents or turns on OpenAI Ultra or
  Claude Ultracode, and each one keeps these limits.
- Cross-provider execution requires an already-configured, verified route
  exposed by the host, passing only permitted task data. The skill does not
  install bridges, run provider CLIs implicitly, copy credentials or agent
  homes, or change persistent defaults.
- Session model or effort switches require an exposed session control within
  authorized scope and preserve explicit user selections and saved defaults.

## Reporting a vulnerability

Report a security issue through a private GitHub security advisory. Do not put
credentials, private transcripts, personal data, or unpublished project material
in an issue or example prompt.
