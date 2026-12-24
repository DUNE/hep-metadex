# OpenCode

This page is for maintainers and contributors of any repository running
the workflow scaffolding whose **agent harness** is OpenCode. It covers
per-task model routing — pinning each named agent to a model of your
choosing — plus the harness settings that keep delegated subagent work
fast and resilient. The core rule in one sentence: the kit ships agent
*roles* (system prompts and permissions) without models, and
per-deployment model choice lives in configuration the kit never
touches. Roles ship, models stay home. For how the scaffolding reaches a
repository, see [setup.md](../setup.md).

## The Configuration Split

OpenCode reads two configuration layers, and the split is the method:

- **Global config** — `~/.config/opencode/opencode.json`, yours alone and
  shared by every project on your machine: provider definitions, API
  keys, and your default session model.
- **Project-local config** — `opencode.json` or `opencode.jsonc` at the
  repository root, or the same filenames under `.opencode/`: the
  per-actor **model pins** and **step caps** that route and bound this
  repository's work.

The project-local files are personal. They are gitignored and classified
never-touch in the kit manifest, so kit installs and updates never touch
them, and git never sweeps one into an accidental commit.

## Pinning Models per Task

1. Copy [opencode.json.example](../../../opencode.json.example) to
   `opencode.json` or `opencode.jsonc` at the repository root.
2. Uncomment the `agents` block and substitute your own provider/model
   IDs for the kit's subagents — `senior-dev`, `senior-qa`,
   `adversarial-author`, `adversarial-reviewer` — and OpenCode's
   built-ins — `explore`, `general`, `title`, `summary`.
3. Keep any credential a reference, never a literal key — `{env:VAR}`
   (the template's provider block shows the pattern) or `{file:path}`,
   which substitutes a key file's contents. A provider's `env` field
   lists environment-variable *names* that may hold the credential;
   pasting the key itself there silently delivers nothing.

The shape of a pin (placeholder IDs; yours take their place):

```json
"agents": {
  "senior-dev": { "model": "your-provider/strong-model" },
  "explore":    { "model": "your-provider/small-model#instruct" }
}
```

## Bounding Subagents with Step Caps

An agent entry accepts one more knob beside its model: `steps`, a
positive maximum number of model steps. On the final step OpenCode
removes the agent's tools and asks it to summarize in text, so a capped
agent always ends with a usable report instead of a runaway loop or a
truncated run. A new prompt resets the allowance.

Cap the bounded, artifact-producing subagents; leave the implementer
free:

- `senior-qa`, `adversarial-author`, `adversarial-reviewer` — around
  10–12 steps; their job is one artifact, not open-ended work.
- `senior-dev` — leave uncapped; strict-TDD implementation runs need
  the headroom.

```json
"senior-qa":          { "model": "your-provider/mid-model#low", "steps": 12 },
"adversarial-author": { "model": "your-provider/author-model", "steps": 12 }
```

Step caps live in project-local configuration for the same reason as
model pins: they are per-deployment tuning of a kit-shipped role, not
part of the role itself.

## What the Kit Guarantees

Every kit-owned agent file ships without an active `model` pin — the
placeholder `# model:` lines stay commented — so the pins that apply are
yours, in project-local configuration.

**Warning:** an agent file's frontmatter `model:` pin **overrides**
project-local configuration, and nothing overrides it back short of
editing that kit-owned file. That is why the shipped files keep their
placeholder pins commented out — never uncomment one in a kit-owned
file. This precedence was verified against OpenCode 2.4.4; it is
version-dependent behavior, not a timeless guarantee.

## Efficiency Levers

A model reference is `provider/model#variant`, and the variant is often
the biggest speed win on the same model — for example a `#low`
reasoning-effort level or an `#instruct` thinking-off level; variant
names come from your provider's catalog.

Match the model to the work:

- `senior-dev` — heavy implementation; your strongest coding model.
- `explore` — read-only search; a small, fast model.
- `title`, `summary` — cheap maintenance work; a small, fast model
  again.

### Session warming

While the council or a verification subagent runs, the parent session
sits idle — often long enough for the provider's prompt cache to
expire, so the parent's next turn pays full cold-context latency.
OpenCode's session warming (disabled by default; set it in your global
config) sends periodic keep-alive requests that hold the cache open:

```jsonc
"warming": { "duration": "1 hour" }
```

Weigh the costs before enabling it: keep-alives are real model requests
that consume tokens and rate limits; subagent sessions are never warmed
(they stay active while working, so their cache holds itself); and a
warming request that misses the cache stops warming until the next
normal request, so waste is self-limiting. Verified against OpenCode
2.6.7.

## Session Resilience

OpenCode clients connect to a shared background service that owns
sessions, tool execution, and subagent runs. For delegation-heavy
workflows, two facts and one habit matter:

- **A client disconnect does not stop work.** If the terminal or an SSH
  session dies, parent and subagent sessions keep running in the
  service; reopen the session and continue. Check
  `opencode service status` before touching the service itself.
- **A service restart does stop work.** Applying an OpenCode update
  restarts the service and aborts in-flight runs; sessions persist in
  the database but stay idle. Update when nothing is running.
- **Resume, don't respawn.** An interrupted subagent keeps its full
  context; passing its session ID back to the subagent tool continues
  that exact conversation instead of cold-restarting it. And because
  the kit's artifacts — council notes, task lists, red tests — land on
  disk as work proceeds, even a fresh subagent picks up from files
  rather than starting from zero.

For visibility away from the terminal, terminal clients read
`~/.config/opencode/cli.json`: notifications, the `subagent_done`
sound, and terminal result badges make background completions —
including this kit's merge-approval gates — hard to miss.

## Worked Example: NRP-Hosted Models

NRP publishes a ready-made OpenCode configuration — default model,
maintenance pins, and the model catalog — in its
[client-configurations
documentation](https://nrp.ai/documentation/userdocs/ai/llm-managed/client-configs/).
The same page carries configuration sections for other agent harnesses —
Claude Code, Crush, pi, omp, Kimi Code, Copilot CLI.

## Limits and Migration

`.gitignore` keeps personal config out of *accidental* commits only. It
does not untrack an already-committed file — a repository that committed
an `opencode.json` before this protection removes it manually with
`git rm --cached opencode.json` — and it is no defense against a
deliberate `git add -f`. Never put credentials in any committed file.
