# OpenCode

This page is for maintainers and contributors of any repository running
the workflow scaffolding whose **agent harness** is OpenCode. It covers
per-task model routing — pinning each named agent to a model of your
choosing. The core rule in one sentence: the kit ships agent *roles*
(system prompts and permissions) without models, and per-deployment model
choice lives in configuration the kit never touches. Roles ship, models
stay home. For how the scaffolding reaches a repository, see
[setup.md](../setup.md).

## The Configuration Split

OpenCode reads two configuration layers, and the split is the method:

- **Global config** — `~/.config/opencode/opencode.json`, yours alone and
  shared by every project on your machine: provider definitions, API
  keys, and your default session model.
- **Project-local config** — `opencode.json` or `opencode.jsonc` at the
  repository root, or the same filenames under `.opencode/`: the
  per-actor **model pins** that route this repository's work.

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
3. Keep any credential an `{env:VAR}` environment reference, never a
   literal key — the template's provider block shows the pattern.

The shape of a pin (placeholder IDs; yours take their place):

```json
"agents": {
  "senior-dev": { "model": "your-provider/strong-model" },
  "explore":    { "model": "your-provider/small-model#instruct" }
}
```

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
