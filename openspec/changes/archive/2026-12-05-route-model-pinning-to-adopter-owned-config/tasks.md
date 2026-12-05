> Verification approach for this change (issue #60 deliverables and out-of-scope;
> ADR-0015; design D1–D8, Risks): acceptance-suite scaffolding stays deferred —
> no `acceptance-tests/` exists to extend, the repository is zero-runtime, and
> the precedent from #47 allocates acceptance wiring to its own change. The
> delta scenarios verify at their observable boundaries: `git check-ignore`
> for the gitignore scenario, file inspection for the kit artifacts, the
> strict docs build for `docs-site`, and spec validation on `valid: true`
> (non-strict per ADR-0003 — fenced Gherkin is the single scenario source).
> File edits go through the senior-dev subagent in small batches, per the
> project context; senior-qa is not engaged — there is no acceptance wiring in
> this change. `tasks.md` is zone-neutral; every group below is code zone
> (nothing under `openspec/` is edited at apply time beyond these checkboxes).

## 1. Protection first — gitignore (code zone)

- [x] 1.1 Via the senior-dev subagent: add four anchored `.gitignore` entries — `/opencode.json`, `/opencode.jsonc`, `.opencode/opencode.json`, `.opencode/opencode.jsonc` — under a comment naming them personal OpenCode configuration (design D8; spec: `harness-model-config`, "Adopter-owned personal configuration"); verify `git check-ignore -v` reports each path ignored
- [x] 1.2 Commit as `chore(build): ignore personal OpenCode configuration (#60)` — `.gitignore` only

## 2. Inert example template (code zone, kit-owned)

- [x] 2.1 Via the senior-dev subagent: rewrite `opencode.json.example` as the inert template — the `$schema` reference plus a fully commented per-actor pin mechanism (placeholder provider/model IDs for the kit's subagents and the maintenance agents), a commented provider block demonstrating `{env:VAR}` key substitution, and a commented pointer to NRP's published client configurations (https://nrp.ai/documentation/userdocs/ai/llm-managed/client-configs/) for NRP-hosted models; nothing uncommented except `$schema` (design D4; spec: `harness-model-config`, "Inert shipped template")
- [x] 2.2 Verify inert-when-copied at the OpenCode boundary: copy the template verbatim to a scratch `opencode.json`, confirm the loaded configuration carries no agent pin and no provider, and remove the scratch copy (spec: `harness-model-config`, "Copying the template configures nothing") — *apply note: verified differentially in scratch locations (empty control vs. template-copy, both target filenames) so the live personal config was never shadowed; the first query against a cold-booted location returned a spurious unresolved agent, which re-queries of the settled state disproved — a probe artifact, not template behavior*
- [x] 2.3 Commit as `docs(opencode): ship the inert model-pinning template (#60)`

## 3. Manifest ownership classes (code zone, kit-owned)

- [x] 3.1 Via the senior-dev subagent: add the never-touch entries `opencode.json`, `opencode.jsonc`, `.opencode/opencode.json`, `.opencode/opencode.jsonc` and the kit-owned entries `opencode.json.example`, `docs/harnesses/` to `KIT-MANIFEST.yaml` (design D3; spec: `kit-releases`, "KIT-MANIFEST ownership classes")
- [x] 3.2 Run the maintainer toolchain's manifest-reading checks (`uv run pytest tools/ -q`) and confirm the new entries break nothing and every copy-list path still maps to exactly one class — *apply note: the documented runner is `uv run python -m unittest discover -s tools -p "*_test.py"` (the parenthetical above guessed pytest, which the dev group does not carry); the gate's path-list test was updated to the current 18-entry manifest, which also resolved the pre-existing #9 drift that #47 had flagged for a follow-up — 99/99 green*
- [x] 3.3 Commit as `feat(kit): classify personal OpenCode config never-touch and harness docs kit-owned (#60)`

## 4. Harness documentation (code zone, kit-owned)

- [x] 4.1 Via the senior-dev subagent: create `docs/harnesses/opencode.md` — the global-versus-project configuration split, the personal-config workflow (copy the template, substitute your provider's IDs, gitignored never-touch), the variant levers, the frontmatter-override invariant recorded with its verified OpenCode 2.4.4 version, the gitignore limits and the already-committed migration note, and a worked-example section linking NRP's published client-configurations page with attribution (no embedded provider configuration; the page also covers other harnesses) (design D5; spec: `harness-model-config`, "Documented method ships with the kit", "Documentation records the override invariant and a linked worked example")
- [x] 4.2 Add the glossary entries **agent harness** and **model pin** to `glossary/technical.md` (design D7)
- [x] 4.3 Cross-link the page from `docs/index.md` (Where to start) and `docs/setup.md` (Agent-Assisted Bootstrap), and update the `opencode.json.example` bullet in `docs/maintainer.md`'s Repository Configuration to describe the template and the adopter-owned configuration layer (spec: `harness-model-config`, "The method is reachable from the onboarding path")
- [x] 4.4 Commit as `docs(harnesses): document adopter-owned model pinning for OpenCode (#60)`

## 5. Site navigation (code zone, repo-local)

- [x] 5.1 Via the senior-dev subagent: add the top-level "Agent Harnesses" section to `zensical.toml`'s nav after Getting Started, containing the OpenCode page at `harnesses/opencode.md`, with titles in configuration and no page gaining front-matter (design D6; spec: `docs-site`, "Site landing page and full navigation")
- [x] 5.2 Verify locally: `uv run tools/docs_site.py build` exits strict-green, the derived `.site-src.toml` carries the section after Getting Started, and the built `site/` output shows the Agent Harnesses sidebar section with the OpenCode entry covering all eight pages (spec: `docs-site`, "Harness pages group under the Agent Harnesses section", "No docs page is dropped from navigation")
- [x] 5.3 Commit as `docs(site): add the Agent Harnesses section (#60)`

## 6. Agent-file warnings (code zone, kit-owned)

- [x] 6.1 Via the senior-dev subagent: strengthen the commented `# model:` placeholder lines in `.opencode/agent/adversarial-author.md` and `.opencode/agent/adversarial-reviewer.md` with a comment-only warning that uncommenting a pin overrides every adopter's project-local configuration; no other change to either file (design D2; spec: `harness-model-config`, "Kit ships unpinned agent roles")
- [x] 6.2 Commit as `docs(agents): warn that uncommenting model pins overrides adopter config (#60)`

## 7. Verification, PR, and kit release

- [x] 7.1 Run `openspec validate route-model-pinning-to-adopter-owned-config --type change` and confirm `valid: true` (non-strict per ADR-0003; the CLI's fenced-scenario step warnings are the known issue ADR-0003 records)
- [x] 7.2 Sweep the deliverables against issue #60's rules: four gitignore paths ignored; the template inert with `{env:VAR}`-only credential examples, placeholder identifiers, and the commented NRP pointer; the six manifest entries present; the doc covers split, workflow, levers, invariant with version, the attributed worked-example link with no embedded provider configuration, and both cross-links; the nav section present; both agent warnings in place; no cli-owned file touched; no active `model` pin in any kit-owned agent file
- [x] 7.3 Bump the kit version file (`.metadex-kit`, patch) inside the implementation PR so the merge to `main` cuts the kit release containing this change's kit-path commits (ADR-0009, ADR-0010) — *apply note: the task omitted the changelog entry the release gate requires; the first release run refused with "CHANGELOG.md has no section for [1.2.1]" and PR #66 landed the kit-scoped 1.2.1 section*
- [x] 7.4 After the planning PR merges to `main`, cut the apply branch per the apply workflow, push, and open the implementation PR referencing issue #60; confirm the strict docs gate, `openspec validate`, and the kit reminder run green on the PR — *apply note: PR #63, seven zone-clean commits, all three gates green, Pages correctly skipping on the PR*
- [x] 7.5 Present the implementation PR at the human review gate — link, checks status, change summary — and wait for explicit merge-time approval; merge only on that approval (openspec-git-discipline; a task-list step is not the approval and the gate exempts no change type) — *apply note: gate presented with all checks green; the maintainer merged the PR personally*
- [x] 7.6 After merge: confirm the kit release published with this change's kit-touching commits contained (the archive gate's requirement), and confirm the next Pages deploy serves the Agent Harnesses section; archive then proceeds via the archive workflow with OpenSpec Sync — *apply note: the first release run also failed at bundle assembly — the workflow's tar derivation read every manifest path and the never-touch files are absent from the checkout; PR #67 made the derivation class-aware (never-touch dropped at source, per the manifest's class definition), after which v1.2.1 published with all three assets; the kit release gate PASSES (all 5 kit-touching commits contained); the live site serves the Agent Harnesses section with the OpenCode page and the where-to-start cross-link*
