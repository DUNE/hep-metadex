## Why

The **workflow scaffolding** (the kit) ships four subagents — `senior-dev`, `senior-qa`, `adversarial-author`, `adversarial-reviewer` — whose `model` frontmatter is deliberately unset or commented out, so every actor inherits the session's default model. That is the right default: contributors and adopters drive the kit through different **agent harnesses** (the class of tools — OpenCode, Claude Code, Codex — that run the `/opsx-*` lifecycle commands) against different model providers, so a model choice committed to kit-owned files would either break for anyone without that provider or silently override their own configuration.

What is missing is the supported way to choose models. An adopter who wants per-task routing — a **model pin**, a per-actor model reference in project-local OpenCode configuration — has no documented path, even though the mechanism works. Probe agents running OpenCode 2.4.4 (findings recorded in the **Intent material** for issue #60) verified the mechanism and exposed one sharp edge:

- An `agents.<id>.model` entry in project-local `opencode.json` merges with a model-free markdown agent and is actually served, including `#variant` resolution.
- A markdown frontmatter `model:` pin *wins* over a project-local `opencode.json` entry — a pin shipped in a kit-owned agent file could not be overridden without editing kit-owned files.

Nothing documents or protects this today: `opencode.json.example` is a schema-only stub; a personal `opencode.json` shows up as untracked and can be swept into a commit along with any provider keys it embeds; `KIT-MANIFEST.yaml` assigns the personal-config paths no ownership class, so kit install/update reconciliation has no rule for them; and the **Documentation site** has no harness-setup section, leaving every adopter to rediscover the mechanism — and its override hazard — by trial and error. This change documents the supported method, protects the adopter-owned paths in the manifest and `.gitignore`, and makes the shipped template safe to copy.

## What Changes

One new capability, `harness-model-config`, and two modified ones, `kit-releases` and `docs-site`. The new capability is stated harness-agnostically — the kit ships agent roles without model pins, and per-actor model routing lives in adopter-owned configuration the kit never touches — with OpenCode as the first documented instance; future harness pages (Claude Code, Codex) extend the same capability rather than add new ones.

Concretely:

- **`opencode.json.example`** (kit-owned, newly on the copy list) grows from a schema-only stub into a template for the per-actor pin mechanism: placeholder provider/model IDs, a commented provider block demonstrating `{env:VAR}` key substitution, and no live pins — inert when copied, with a commented pointer to NRP's published client configurations for NRP-hosted models.
- **`.gitignore`** (repo-local) gains anchored entries excluding `opencode.json`/`opencode.jsonc` at the repo root and directly under `.opencode/`, so personal configuration cannot be swept into an accidental commit.
- **`KIT-MANIFEST.yaml`** classifies personal OpenCode configuration — both `opencode.json` and `opencode.jsonc` — as never-touch, and `opencode.json.example` plus the new `docs/harnesses/` directory as kit-owned.
- **New `docs/harnesses/opencode.md`** (kit-owned) is the method doc. It teaches the "roles ship, models stay home" split — providers, keys, and the default model live in the user's global config; per-actor **model pins** live in project-local `opencode.json(c)` — and records the invariant that a frontmatter pin overrides project-local config and cannot be overridden without editing the kit-owned file, noting the OpenCode version it was verified against. It covers the personal-config workflow and variant levers (`#low`, `#instruct`), and its worked example links the provider's published client-configuration documentation (NRP's public configs page, which also covers other harnesses) with attribution rather than embedding any provider configuration — nothing to scrub, nothing to keep in sync, and no unlicensed content forked into kit-owned documentation.
- **Site navigation** (`zensical.toml`, repo-local) gains a top-level "Agent Harnesses" section after Getting Started, containing one page titled OpenCode at `harnesses/opencode.md`, cross-linked from `docs/index.md` (Where to start) and `docs/setup.md` (Agent-Assisted Bootstrap). Nav titles stay in configuration.
- **`docs/maintainer.md`** updates the `opencode.json.example` bullet under Repository Configuration to match the new template.
- **`.opencode/agent/adversarial-author.md` and `adversarial-reviewer.md`** — the only kit-owned agent files carrying placeholder `# model:` lines (`senior-dev.md` and `senior-qa.md` carry none) — receive comment-only strengthening warning that uncommenting a pin there overrides every adopter's project-local configuration.

Decisions deliberately left open for this change's later artifacts: how the manifest expresses the two personal-config filenames (one pattern or two explicit entries); the exact wording of the example template's comments and the agent-file warnings.

Out of scope: no **model pins** in kit-owned or cli-owned files (agent frontmatter stays commented; `/opsx-*` command files untouched); no harness pages beyond OpenCode; no changes to agent roles, system prompts, or permissions; no repo- or org-wide model standardization, enforcement policies, or personal-config validation tooling; no usable provider definitions or real credentials committed anywhere — the doc's worked example is an attributed link, committing nothing; no changes to users' global OpenCode configuration.

There are no breaking changes: agent frontmatter stays commented, the manifest additions are additive, and existing **experiment repositories** see no difference until they update the kit.

## Capabilities

### New Capabilities

- `harness-model-config` — one new spec at `specs/harness-model-config/spec.md`, stated harness-agnostically with OpenCode as the first documented instance:
  - *Added — kit ships unpinned roles*: kit-owned agent files ship without an active `model` pin, so per-deployment pins in project-local configuration apply; the method's documentation records the frontmatter-override invariant and the OpenCode version it was verified against.
  - *Added — adopter-owned personal configuration*: `opencode.json`/`opencode.jsonc` at the repo root or under `.opencode/` are adopter-owned — gitignored in this repository, and never bundled, installed, or fast-forwarded by the kit. The behavioral rule lives here; `kit-releases` carries only the manifest classification that enforces it.
  - *Added — inert shipped template*: `opencode.json.example` configures nothing when copied — placeholder provider/model IDs, `{env:VAR}` credential substitution, no live pins.
  - *Added — documented method*: the supported method ships as kit-owned documentation (`docs/harnesses/`): the global-versus-project configuration split, the personal-config workflow, variant levers, and an attributed link to the provider's published client-configuration documentation as the worked example.

### Modified Capabilities

- `kit-releases` — one delta at `specs/kit-releases/spec.md`:
  - *Modified — KIT-MANIFEST ownership classes*: the never-touch class gains `opencode.json` and `opencode.jsonc` (alongside `openspec/config.yaml`); the kit-owned class gains `opencode.json.example` and `docs/harnesses/`. Additive only — existing experiment repositories are unaffected until they update the kit.
- `docs-site` — one delta at `specs/docs-site/spec.md`:
  - *Modified — Site landing page and full navigation*: the nav gains a top-level "Agent Harnesses" section after Getting Started containing the OpenCode page; section and page titles remain in `zensical.toml` configuration with no page gaining front-matter, and the strict link-validating build must still pass.
  - The remaining requirements are unchanged constraints this change must keep passing.

## Impact

- **Kit-shipped paths (a Kit release is required before archive, enforced by the Kit release gate):** `KIT-MANIFEST.yaml`, `opencode.json.example` (newly kit-owned), new `docs/harnesses/opencode.md` (newly kit-owned directory), and comment-only edits to `.opencode/agent/adversarial-author.md` and `adversarial-reviewer.md`. No cli-owned files change.
- **Repo-local paths (not kit-shipped, no kit-release implication):** `.gitignore`, `zensical.toml`, `docs/index.md`, `docs/setup.md`, `docs/maintainer.md`, and new glossary entries (**agent harness**, **model pin**) in `glossary/technical.md` — the last per the glossary skill's standing authoring convention; `glossary/` is hep-metadex-local reference content.
- **Runtime behavior unchanged:** every actor still inherits the session default until the adopter pins a model themselves; agent roles, system prompts, and permissions are untouched. No code, API, or dependency changes.
- **Adoption semantics:** additive manifest classes only. One migration edge: gitignore never untracks an already-committed `opencode.json` — an experiment repository that committed one before updating removes it manually.
- **Documentation site:** one new page and one new nav section; the Zensical strict build must pass with the new cross-links.
- **Security posture:** kit-shipped files contain no credentials by construction — every shipped credential example uses `{env:VAR}` substitution — and the gitignore entries keep personal-config paths out of accidental commits. Gitignore does not untrack already-committed files and is no defense against a deliberate `git add -f`.
- **Specs:** delta specs for the three capabilities sync to the **OpenSpec Store** at archive.
