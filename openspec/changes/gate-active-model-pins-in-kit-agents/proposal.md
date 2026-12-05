## Why

ADR-0015 and the `harness-model-config` capability establish the invariant: kit-owned agent files ship without an active `model:` frontmatter pin, because such a pin overrides every adopter's **Model pin** — the project-local `agents.<id>.model` reference — and cannot be overridden without editing the kit-owned file (frontmatter-override behavior verified against OpenCode 2.4.4 during #60). Today the invariant is enforced by convention only — the warning comments above the placeholder `# model:` lines in `.opencode/agent/adversarial-author.md` and `adversarial-reviewer.md`, plus the `harness-model-config` requirement "Kit ships unpinned agent roles" — so nothing mechanical stops a future kit change from reintroducing an active pin: it would ship silently in a **Kit release** and override every adopter's per-task model routing before anyone notices. The verification report for #60 flagged a validation gate as the missing enforcement, and ADR-0015 already records one as a follow-up candidate.

## What Changes

- A repo-local, stdlib-only check — following the `tools/kit_release_gate.py` pattern, with a unit-test suite — that fails when any kit-owned agent file (per `KIT-MANIFEST.yaml`) carries an active `model:` frontmatter pin: an uncommented `model:` key with a value inside the file's YAML frontmatter.
- The check is comment-tolerant: it passes while placeholder `# model:` lines remain commented, and it does not trip on comment-only mentions such as the warning lines.
- On failure it names the offending file and points at the documented invariant (`docs/harnesses/opencode.md` § "What the Kit Guarantees").
- The repository's validation boundary runs the check on every pull request and push to `main`, so an active pin fails loudly instead of shipping silently.
- `docs/maintainer.md` records the gate alongside the existing invariant documentation, with divergence-manifest rows for any new repo-local automation the design adds.
- `glossary/technical.md` gains the term **Agent pin gate**.

No breaking changes: the gate adds a failing check where none existed; the kit-owned agent files, adopter-side configuration, and everything on the kit copy list are untouched.

Decisions deliberately left open for design.md: whether the check is a new tool or an extension of the existing **Kit release gate**; which workflow carries it; and whether the release machinery — `release.yml`'s pre-publish gates or the archive-time **Kit release gate** — also refuses a bundle containing an active pin. Two constraints narrow the field: `validate.yml` is kit-owned and ships to adopters, so a repo-local `tools/` script running there would need a guarded, host-conditional step and would change kit paths (a **Kit release** follows); and `release.yml` cuts from `main`, which the pull-request leg of the check reviews before merge.

Out of scope: no changes to the agent files themselves, and no opinion on what models adopters pin; no validation of adopter-side personal configuration (gitignored, never-touch, outside the repository's reach); no general OpenCode-configuration linting beyond the active-pin check; and no new harness-documentation capabilities beyond the maintainer-docs note — the kit-owned `docs/harnesses/opencode.md` already documents the invariant.

## Capabilities

### New Capabilities

- `agent-pin-gate`: mechanical enforcement of the unpinned-agents invariant at the repository's validation boundary — a kit maintainer, or the CI pipeline acting for them, catches an active pin before it ships, and **Workflow scaffolding** adopters are the downstream beneficiaries. It follows the structural precedent of `kit-release-discipline` (ADR-0010), which spec'd release enforcement separately from `kit-releases`: `harness-model-config` states the invariant, this capability enforces it. The spec will carry requirements for:
  - the gate check — fail when any kit-owned agent file (per `KIT-MANIFEST.yaml`) carries an active `model:` frontmatter pin (an uncommented `model:` key with a value inside the file's YAML frontmatter); pass otherwise
  - comment tolerance — placeholder `# model:` lines that remain commented never trip it, nor do comment-only mentions such as the warning lines
  - CI wiring — the check runs on every pull request and push to `main`
  - failure-message content — the message names the offending file and points at the documented invariant (`docs/harnesses/opencode.md` § "What the Kit Guarantees")
  - maintainer-docs recording — the gate is recorded in `docs/maintainer.md` alongside the existing invariant documentation

### Modified Capabilities

- None. `harness-model-config`'s requirements are unchanged — "Kit ships unpinned agent roles" states the invariant and this change enforces it; the gate is maintainer-facing repo-local automation at the repository's validation boundary, a different actor and boundary from the adopter-facing capability.

## Impact

**Repo-local (none of it on the kit copy list):**

- `tools/` — the check script and its unit-test suite, within the **Maintainer toolchain** (ADR-0006 Python/uv): stdlib-only, no new dependencies.
- `.github/workflows/` — the CI step running the check on every pull request and push to `main` (which workflow carries it is the open design decision). The step runs the check itself, which is stdlib-only, so the runner's preinstalled `python3` suffices and no new Actions are needed (the DUNE org policy admits only DUNE-owned, GitHub-created, or org-allowlisted ones).
- `docs/maintainer.md` — the maintainer-docs note recording the gate, plus divergence-manifest rows for any new repo-local automation.
- `glossary/technical.md` — the **Agent pin gate** term.
- `openspec/` — this change's own artifacts.

**Kit-shipped:**

- None expected, so no **Kit release** should result: `tools/`, `docs/maintainer.md`, `glossary/`, and the repo-local workflows never ship. Only if design chose the kit-owned `validate.yml` as the carrier would kit paths change — a **Kit release** would follow, and the shipped-scaffolding documentation would need review for what adopters' validation step then includes. In every branch the kit-owned agent files and the `harness-model-config` spec are untouched: the gate guards the kit without editing it.
