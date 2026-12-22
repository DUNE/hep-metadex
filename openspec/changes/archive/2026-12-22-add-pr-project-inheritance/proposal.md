## Why

Pull requests here carry their issue as a `(#N)` title suffix from birth, but nothing carries the issue's GitHub Project membership onto the PR — the Projects field is set by hand or left empty, so the project board under-reports in-flight changes to the maintainers who track them. The blockers that kept this manual are cleared as of the 2026-12-18 verification (the board is public and the lookup path was exercised live), and the credential route is settled, so the automation mapped out by the 2026-12-06 exploration can land.

## What Changes

- Add **Project inheritance**: a new repo-local advisory GitHub Actions workflow, `.github/workflows/pr-project-inheritance.yml`, following the **Kit reminder** pattern — DUNE-policy header comment, minimal permissions, no checkout (title and node ID arrive in the event payload), and untrusted-input hygiene (the PR title is untrusted text and never travels through inline `${{ }}` interpolation). On `pull_request: opened` and `edited` it parses the `(#N)` reference from the PR title, resolves the GitHub Projects the referenced issue belongs to, and adds the PR to each. Inheritance is evaluated at event time and is additive-only: it never removes items and does not track later issue-side project changes; board curation stays with the board's owners.
- Skip and degrade gracefully, never block: a title with no `(#N)` reference, an unresolvable reference (nonexistent issue, cross-repository number), or a project the credential cannot access is skipped — per project, not whole-run — with at most an advisory annotation. A missing or invalid credential is itself a graceful-skip condition, never a failed check. No association outcome fails the status, and the check must not be made required in branch protection.
- Re-running is safe: sequential re-runs on the same PR never create duplicate project items; concurrent runs are a known race (no API-level dedupe), to be mitigated in design with a per-PR concurrency group (the kit-reminder precedent).
- Provision the project-writing credential: a classic PAT with `repo` + `project` scopes in one repository secret, consumed directly as `GH_TOKEN` by the preinstalled `gh` — the workflow uses zero actions, so the DUNE Actions policy is satisfied with nothing to vet. Honest costs recorded for design: fork-opened PRs do not receive repository secrets and are skipped (whether to serve them via `pull_request_target` is an explicit design question — the zero-actions, no-checkout shape is what would make that defensible); clones inherit the workflow file but it stays inert until a secret is configured; board writes are attributed to the PAT's owning account; expiry or revocation silently degrades to advisory skips. The documented upgrade path to an org GitHub App — issue #91's shared-credential future — requires a token-minting action and therefore breaks the zero-actions property; it is recorded as a tradeoff, not implemented here.
- Record the kit-layer choice: the workflow is repo-local, never kit — a new row in `docs/maintainer.md`'s Intentional Divergences table (the `kit-reminder.yml`/`agent-pin-gate.yml` precedent); `KIT-MANIFEST.yaml` is untouched and no kit release is triggered. This record is a change-level deliverable carried by tasks and acceptance, not a capability-spec requirement.
- Introduce the glossary term **Project inheritance** and a new capability, `pr-project-inheritance`, capturing the automation's requirements.

## Capabilities

### New Capabilities

- `pr-project-inheritance`: **Project inheritance** — the repo-local advisory automation that adds a pull request to the GitHub Projects its title-referenced issue belongs to, evaluated at PR-open/edit events and additive-only. The capability covers: `(#N)` title parsing with untrusted-input hygiene; graceful, advisory-only skips for missing references, unresolvable references, inaccessible projects, and missing credentials; per-project rather than whole-run failure isolation; duplicate-free sequential re-runs; and the credential constraint that project writes use a PAT or App secret, never `GITHUB_TOKEN`, with every used action satisfying the DUNE Actions policy.

### Modified Capabilities

None. The new workflow sits within the workflow-action-pinning invariant's scope and satisfies it vacuously — zero actions, no checkout — so no requirement text changes; a future revision that adds an action step must reconcile with that spec. The kit-manifest consistency expectation is met by the new divergence row, which is documentation, not spec-level behavior.

## Impact

- **Automation**: one new repo-local workflow, `.github/workflows/pr-project-inheritance.yml` — preinstalled `gh` only, no new dependencies, no maintainer-toolchain involvement; not kit-distributed (a full clone inherits the file, which runs and skips harmlessly without a credential).
- **Credentials**: one repository secret (classic PAT, `repo` + `project` scopes); `GITHUB_TOKEN` is repository-scoped, cannot access Projects, and is explicitly not used. Setup and rotation steps are documented for maintainers in the maintainer documentation (design selects the exact home).
- **GitHub API surface**: GraphQL reads and writes (`issue.projectItems`, `addProjectV2ItemById`) as the PAT identity; membership resolves at runtime — no board identity in code. The `edited` trigger fires on any PR edit, so incidental edits re-evaluate harmlessly; rate-limit posture under a shared personal PAT is a design consideration.
- **Docs and kit layer**: one new Intentional Divergences row in `docs/maintainer.md`; **Workflow scaffolding** untouched; no kit release, no adopter redistribution.
- **Specs and glossary**: the new `pr-project-inheritance` capability spec and the **Project inheritance** glossary entry.
- **Unchanged by design**: the `(#N)` title-suffix and archive-phase-only `Closes #N` conventions; board-side configuration; curation of issue-to-project membership; removal of PRs from boards (the automation never removes).
- **Downstream**: issue #91's shared-credential migration path is documented, not implemented.
