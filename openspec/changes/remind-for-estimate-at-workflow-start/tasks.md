> Verification approach for this change (issue #113 deliverables and out-of-scope;
> the delta spec's ten scenarios; design D1–D7, Risks): acceptance-suite
> scaffolding stays deferred — no `acceptance-tests/` exists to extend, the
> repository is zero-runtime, and the precedent from #47, #60, #68, and #99
> allocates acceptance wiring to its own change. The delta scenarios verify at
> their observable boundaries: the two file edits by inspection and `git diff`
> against the design's pinned wording (D1, D7); the carrier and no-kit-path
> scenarios by inspection of the changed paths alone; spec validation on
> `valid: true` (non-strict per ADR-0003 — fenced Gherkin is the single
> scenario source; the CLI's fenced-scenario step warnings are the known issue
> ADR-0003 records); and the reminder's behavioral scenarios — the prompt, the
> silence, the decline — get their first dogfood on the next new or propose
> run after the implementation merges, recorded here as the follow-up
> observation, not a gate. The apply guidance's test-first cycle has no target
> in this change: both deliverables are prompt-level guidance and prose, so
> there is no runnable unit to redden. File edits go through the senior-dev
> subagent in small batches, per the project context; senior-qa is not
> engaged — there is no acceptance wiring in this change. `tasks.md` is
> zone-neutral; the group headers below carry the BDD zone markers, and no
> commit mixes zones: the `openspec/config.yaml` context-block addition is
> specs zone (spec-as-source zone rules), the `docs/measurement.md`
> filer-checklist note is code zone.

## 1. The context-block reminder (specs zone)

- [x] 1.1 Via the senior-dev subagent, add the reminder paragraph to `openspec/config.yaml`'s `context: |` block, after the subagent-routing lines — the exact wording design D1 pins, verbatim, including the named-or-linked issue test, the parse notion, the once-before-the-branch-cut prompt, the rubric link, the never-suggest rule, the answer/decline/uneditable outcomes, and the silent-when-present rule (design D1–D5; spec: `enhancement-factor-measurement`, "The new and propose workflows remind for the unassisted baseline estimate at workflow start")
- [x] 1.2 Confirm the injection still works end to end: run `openspec instructions tasks --change "remind-for-estimate-at-workflow-start" --json` (or any artifact's instructions) and confirm the returned `context` carries the new paragraph intact — the context field still parses and stays far under the 51,200-byte ceiling
- [ ] 1.3 Commit as `chore(openspec): remind for the unassisted estimate at new and propose workflow start (#113)` — the config edit alone, specs zone (task-checkbox updates may ride along; `tasks.md` is zone-neutral)

## 2. The filer-checklist note (code zone)

- [ ] 2.1 Via the senior-dev subagent, add the note to `docs/measurement.md`'s "If you file a change issue" checklist, as a new short paragraph after the "If the maintainer did not file the issue…" paragraph — the exact wording design D7 pins, verbatim: the propose workflow reminds for the estimate when the label is missing — the last clean moment to add it — changing no numbered step (design D7; spec: `enhancement-factor-measurement`, "The new and propose workflows remind for the unassisted baseline estimate at workflow start", scenario "The filer checklist records the last clean moment")
- [ ] 2.2 Commit as `docs(measurement): note the propose-workflow estimate reminder in the filer checklist (#113)` — the measurement doc alone, code zone, separate from every specs-zone commit

## 3. Verification, PR, and archive

- [ ] 3.1 Run `openspec validate remind-for-estimate-at-workflow-start --type change` and confirm `valid: true` (non-strict per ADR-0003; the CLI's fenced-scenario step warnings are the known issue ADR-0003 records)
- [ ] 3.2 Sweep the deliverables against issue #113's rules: the reminder fires only on an identifiable issue whose body lacks the parseable pinned label and stays silent when the label is present; the prompt links the rubric, asks for the maintainer's number, and never suggests one; the label is added on answer, the uneditable body is said-so and proceeded, the decline proceeds unblocked; the prompt precedes the issue-branch cut; and no kit-owned path is touched — no kit version bump, no changelog section, no **Kit release** (ADR-0009, ADR-0010). Confirm by `git diff` that the implementation touched exactly two files — `openspec/config.yaml` and `docs/measurement.md` — beyond the change's own artifacts
- [ ] 3.3 After the planning PR merges to `main`, cut the apply branch `113-apply-remind-for-estimate-at-workflow-start` per the apply workflow, push, and open the implementation PR referencing issue #113; confirm the repository's checks run green on the PR — `openspec validate`, the Mermaid lint, the agent pin gate, and the **Kit reminder** reporting no kit paths touched
- [ ] 3.4 Present the implementation PR at the human review gate — link, checks status, change summary — and wait for explicit merge-time approval; merge only on that approval (openspec-git-discipline; a task-list step is not the approval and the gate exempts no change type)
- [ ] 3.5 After merge: run the **Kit release gate** (`uv run tools/kit_release_gate.py 113`) and confirm it passes reporting no kit paths touched; archive then proceeds via the archive workflow with OpenSpec Sync and the repository's standing archive guidance. The change's own dogfood — the reminder firing (or staying silent) per the spec scenarios on the next new or propose run — follows the archive as the recorded observation, not a gate
