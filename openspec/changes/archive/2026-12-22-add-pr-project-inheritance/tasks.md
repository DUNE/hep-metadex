> Verification approach for this change (tasks-stage resolution, mirroring the #34 and #35
> precedents and issue #20's suite deferral): no runtime application exists for an acceptance
> runner to boot, so acceptance-suite scaffolding stays deferred until the first runtime
> change; scenario verification here is the validation gate (`valid: true` per ADR-0003),
> scratch-state checks of the title parse and skip logic, the workflow running green on this
> change's own pull requests, and the live inheritance dogfood on the apply pull request once
> the maintainer provisions the PAT — the workflow's project writes need a credential only
> the maintainer can create (ADR-0019), so the live checks follow that manual step.

## 1. Workflow (hep-metadex)

- [x] 1.1 Create `.github/workflows/pr-project-inheritance.yml` (repo-local, never kit): `pull_request` (`opened`, `edited`) trigger (design D1); an empty permissions block — no `GITHUB_TOKEN` usage, all API calls run as the PAT (design D8); the DUNE-org action-policy header comment stating the workflow uses zero actions and preinstalled `gh` only; and the per-PR concurrency group with `cancel-in-progress: true` (design D4)
- [x] 1.2 Implement the credential guard and title parse (design D2, D5, D7): `PROJECTS_PAT` enters via the step's `env:` map and a missing-or-empty value exits green with an advisory annotation; `PR_TITLE` enters the same way — never inline `${{ }}`; the terminal-suffix regex `\(#([0-9]+)\)[[:space:]]*$` supplies the reference or the run exits green with no additions
- [x] 1.3 Implement the GraphQL resolution and diff (design D3): one `gh api graphql` query fetching the referenced issue's `projectItems` (with project IDs) and the pull request's current `projectItems`; an unresolvable reference exits green with an advisory naming the parsed number
- [x] 1.4 Implement per-project propagation (design D3, D6, D8): for each issue project the pull request lacks, run `addProjectV2ItemById`; an inaccessible project draws a `::warning` annotation and the loop continues — per-project isolation, every path exiting 0
- [x] 1.5 Scratch-verify the parse and skip logic: titles with a valid terminal suffix, no suffix, shell metacharacters around a valid suffix, a second nonterminal `(#N)`, and an empty title each parse or skip exactly as the delta spec's scenarios describe (discard scratch artifacts afterward)

## 2. Documentation and glossary (hep-metadex)

- [x] 2.1 `docs/maintainer.md`: document the credential lifecycle per ADR-0019 — PAT creation (`repo` + `project` scopes), storing it as `PROJECTS_PAT`, rotation, the personal-account attribution trade, the fork-run gap with the `pull_request_target` remedy (design D1), and the App upgrade path that ends the zero-actions property; state that the check must never be made required in branch protection (design D8)
- [x] 2.2 `docs/maintainer.md` divergence manifest: add the row for `.github/workflows/pr-project-inheritance.yml` — repo-local maintainer automation, never kit, the `kit-reminder.yml` pattern, citing ADR-0005/ADR-0008 and #80
- [x] 2.3 Add the `Project inheritance` glossary entry to `glossary/technical.md` (house precedent, #34's glossary task): the repo-local advisory automation that adds a pull request to the GitHub Projects its title-referenced issue belongs to
- [x] 2.4 Verify the docs: `uv run tools/docs_site.py build` passes the strict gate; the maintainer-guide edits render; the manifest row links its ADR; the new glossary entry stages as reference content

## 3. Credential (maintainer-side)

- [x] 3.1 Maintainer provisions the credential (manual, per ADR-0019 and the 2.1 steps): create the classic PAT with `repo` + `project` scopes and store it as the `PROJECTS_PAT` repository secret — best done before the apply pull request opens, so the change's own PRs exercise the live path

## 4. Completion and acceptance (hep-metadex, then archive-time)

- [x] 4.1 Run `openspec validate add-pr-project-inheritance --type change` and confirm `valid: true` (the schema's `--strict` guidance is superseded by ADR-0003)
- [x] 4.2 Sweep the `pr-project-inheritance` scenarios against the implemented state: every delta-spec requirement maps to workflow behavior or a documented guard; the advisory-only posture holds on every path; the divergence row and the glossary entry are in place
- [x] 4.3 Commit implementation work per BDD zone rules and conventional commits (`(#80)` subject suffix); cut the apply branch `80-apply-add-pr-project-inheritance` from `main` after the planning merge, push, and open the implementation pull request per the git discipline — open-and-gate: present it at the **Human review gate**; the merge happens only on the maintainer's merge-time approval
- [x] 4.4 Confirm the live dogfood: the workflow runs green on this change's own apply pull request and adds it to issue #80's board (the secret from 3.1); a title edit re-runs as a no-op with no duplicate project item
- [x] 4.5 Archive-time: from `main` with the implementation merged back and a clean working tree, the archive commit carries `Closes #80`
