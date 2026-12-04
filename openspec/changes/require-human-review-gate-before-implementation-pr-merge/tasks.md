> Verification approach for this change (issue #57 deliverables and out-of-scope;
> design, Open Questions, resolved; the #24 precedent): no runtime application
> exists for an acceptance runner to boot, and the acceptance `stack:` key
> deliberately stays unset until a runnable target exists — acceptance-suite
> scaffolding stays deferred. The delta scenarios verify as content-rubric
> checks: the validation gate (`valid: true`, non-strict per ADR-0003 — fenced
> Gherkin is the single scenario source, so the CLI's step-detection warnings
> are expected noise) plus the scripted sweeps in the final group. No `src/`
> work and no acceptance tests exist in this change, so the senior-dev and
> senior-qa subagent routing does not trigger. Every edit is a code-zone file
> (outside `openspec/`); `tasks.md` is zone-neutral. Dogfood, per the change's
> own rule: this task list phrases the implementation-PR step as open-and-gate,
> and this change's own implementation PR is the first to pass through the
> **Human review gate** — the merge is the user-gated step, never this list's
> authority.

## 1. Amend the skill: gate, consent pin, red flag, authoring note (code zone)

- [x] 1.1 In `.agents/skills/openspec-git-discipline/SKILL.md`, add the gate row per design D1 — placed between "Before apply" and "Before archive": *Present the implementation PR — link, checks status, change summary — and wait for explicit merge-time user approval. A task-list instruction to merge is not that approval; the gate exempts no change type.* (spec: Human review gate, scenarios "The gate presents the PR and waits", "A task-list merge step is not approval", "The gate covers every change type") — *apply note: row added verbatim as the seventh Gates row, in workflow order*
- [x] 1.2 Add the Required Checks block per design D1 — *Before the implementation merge: 1. Confirm the PR's checks status. 2. Present the PR — link, checks status, change summary. 3. Wait for explicit merge-time approval (a checked task step is not approval). 4. Merge only on that approval.* — and the presentation-language template beside the skill's two existing "Use this language" blocks — *apply note: block placed between the apply and archive blocks, with its "Use this language to present the PR" template*
- [x] 1.3 Sharpen the core rule's final sentence per design D2 — *Never create commits, branches, or merges unless the user explicitly asks — and for an implementation PR merge, the ask is valid only as explicit, merge-time approval given after the gate's presentation; an approved task-list step is not the ask.* (spec: No-auto-git rule intact, scenario "A checked task step is not the user's ask") — *apply note: first sentence and the three bullets above it untouched*
- [x] 1.4 Add the Red Flag per design D3 — *Merging an implementation PR on a task-list step's authority, or without presenting it and waiting for merge-time approval.* — leaving the existing auto-committing flag untouched (spec: No-auto-git rule intact) — *apply note: added directly after the auto-committing flag*
- [x] 1.5 Add the "Authoring task lists" section per design D4, after Required Checks — *When a change's `tasks.md` is authored, phrase the implementation-PR step as open-and-gate: open the PR, then present it at the gate. Merging is the user-gated step — never write a pre-authorized "Merge the implementation PR" item.* (spec: Human review gate surfaces, scenario "A later change's task list phrases the step open-and-gate") — *apply note: new `## Authoring Task Lists` section between Required Checks and Red Flags*
- [x] 1.6 Confirm the rest of `SKILL.md` is untouched — the Core Rule's first sentence and the "Before propose", "During continue", "After propose", "Before apply", "Before archive", "After archive" rows, the two existing Required Checks blocks and their language templates, and the five existing Red Flags all byte-identical to the pre-change version (spec: Phase sequence and merge discipline preserved, both scenarios; Human review gate, scenario "The planning PR keeps its ask-first flow") — *apply note: `git diff` shows exactly the five intended hunks and nothing else*
- [x] 1.7 Commit as `docs(skill): gate implementation PR merges on merge-time human approval (#57)` — *apply note: commit carries SKILL.md plus this change's zone-neutral `tasks.md` checkbox updates*

## 2. Maintainer guidance: record the full amendment surface (code zone)

- [x] 2.1 Update the `.agents/skills/openspec-git-discipline/` divergence-manifest row in `docs/maintainer.md` per design D5 — the Divergence cell names all three amended gates plus the consent-rule sharpening, the matching Red Flag, and the task-list authoring note; the Reason cell keeps the fork marker and adds the merge-approval policy (spec: Fork recorded and recoverable in maintainer guidance, scenario "A maintainer finds the fork in the divergence manifest") — *apply note: the row names the gate with its presentation content inline and cites (#57)*
- [x] 2.2 Extend the vendored-skill-fork drift-impact bullet per design D6 — a template sync silently reverts the three amended gates, the consent-rule sharpening, and the task-list authoring note; recover by hand-merging upstream changes and re-applying the entire amendment surface (spec scenario "A template sync survives the drift-impact guidance") — *apply note: bullet re-wrapped at the table's existing width, all three gates named*
- [x] 2.3 Update the `AGENTS.md` manifest row per design D7 — the Divergence cell enumerates its pointer lines: the intent-prompt pointer, the **issue branch** convention, and the human review gate line, each re-applied after a template sync; this also fixes the pre-existing undercount of the #24 bullet (spec scenario "The AGENTS.md manifest row records its pointer lines") — *apply note: row now reads "Re-apply every pointer after a template sync"*
- [x] 2.4 Commit as `docs(maintainer): record the full git-discipline amendment surface and its drift impact (#57)` — *apply note: the commit carries docs/maintainer.md plus this change's zone-neutral `tasks.md` checkbox updates*

## 3. Agent surface and glossary (code zone)

- [x] 3.1 Add the sixth bullet to `AGENTS.md` per design D8 — *The agent never merges an implementation PR on a task-list step's authority: it presents the PR — link, checks status, change summary — and waits for explicit merge-time approval; enforced by the openspec-git-discipline skill.* (spec: Human review gate surfaces, scenario "An agent session sees the gate without the skill") — *apply note: appended after the issue-branch bullet, mirroring its "enforced by the openspec-git-discipline skill" closing*
- [x] 3.2 Add the **Human review gate** row to `glossary/technical.md` per design D9 — new row only, no edits to existing content; definition per the settled term, with the use-when and avoid columns scoping it against the **Kit release gate**, the **Kit reminder**, and the lifecycle's merge-gate labels in `docs/usage.md` — *apply note: row appended after Two-tier link rewrite; `git diff` shows one added line, zero edits to existing rows*
- [x] 3.3 Commit as `docs(agents): point agent sessions at the human review gate (#57)` — *apply note: the commit carries AGENTS.md plus this change's zone-neutral `tasks.md` checkbox updates*
- [x] 3.4 Commit as `docs(glossary): define the human review gate term (#57)` — *apply note: the commit carries glossary/technical.md plus this change's zone-neutral `tasks.md` checkbox updates*

## 4. Kit release 1.2.0 (code zone)

- [ ] 4.1 Edit `.metadex-kit`'s `version:` line in place to `1.2.0` per design D10 — the `cli:` pin stays 1.16.0 and nothing appends to the file
- [ ] 4.2 Add the `## [1.2.0] - <date>` section to `CHANGELOG.md` under Added per design D10 — referencing (#57), stating plainly that the **Human review gate** stops adopter agents before every implementation PR merge for merge-time human approval, that a task-list merge step is never authorization, and that the gate applies to every change type; add the release link at the file's link list
- [ ] 4.3 Commit as `chore(kit): release the human review gate as kit 1.2.0 (#57)`

## 5. Verification and completion

- [ ] 5.1 Run `openspec validate require-human-review-gate-before-implementation-pr-merge --type change` and confirm `valid: true` (non-strict per ADR-0003 — fenced Gherkin is the single scenario source, so the CLI's step-detection warnings are expected noise, not failures)
- [ ] 5.2 Scripted sweep of the delta scenarios against the delivered files: the gate row carries link, checks status, and change summary and exempts no change type; the Required Checks block and presentation language are present; the core-rule sentence pins task-list steps as not the ask; the new Red Flag is present; the authoring section prescribes open-and-gate phrasing; the manifest row and drift bullet name the full amendment surface; the `AGENTS.md` manifest row enumerates its three pointer lines; the `AGENTS.md` bullet is present; the glossary row is new-row-only; `.metadex-kit` reads 1.2.0; the changelog section exists with the (#57) reference
- [ ] 5.3 Check issue #57's four rules one by one against the delivered state: no implementation PR merges without explicit merge-time approval presented with link and checks status first; a task-list instruction to merge is not that approval; the gate applies to every change type without exception; the planning-PR flow keeps its ask-first behavior
- [ ] 5.4 Commit any remaining work per conventional commits with the `(#57)` suffix, push the apply branch `57-apply-require-human-review-gate-before-implementation-pr-merge` (cut from `main` after the planning merge), and open the implementation PR referencing issue #57 — phrased open-and-gate per this change's own rule; confirm the **Kit reminder** posts no advisory (the 1.2.0 bump rides the same diff)
- [ ] 5.5 Present the implementation PR at the **Human review gate** — link, checks status, change summary — and wait for the user's explicit merge-time approval; this step never merges on its own or the task list's authority (spec: Human review gate, scenarios "The gate presents the PR and waits", "A task-list merge step is not approval"; this change's own PR is the first through the gate)
- [ ] 5.6 Only on the user's explicit merge-time approval: merge the implementation PR and confirm the release workflow cuts the v1.2.0 **kit release** (ADR-0009/ADR-0010) — the archive phase's **Kit release gate** then passes against it when archive runs from `main`
