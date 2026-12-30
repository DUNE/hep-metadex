## Context

The enhancement measurement's only manual step is the maintainer's **unassisted baseline estimate**, and its recording habit has no lifecycle surface: the first two measured-lifecycle closes (#91, #110) advisory-skipped unmeasured, and #99 was saved only by a hand-added label at propose start. The delta spec (`specs/enhancement-factor-measurement/spec.md`) pins the reminder's observable rules; the proposal (`proposal.md`) carries the motivation and the two maintainer-resolved decisions — silent when no issue is identifiable, and rubric-link-only prompting. This design decides how the reminder is worded and where it fires.

The vehicle is fixed by the issue and ADR-0008's routing rule: the `openspec/config.yaml` context block — the repo-local, never-shipped injection point that already carries the subagent-routing discipline. How each workflow consumes it differs, and the wording must live with that difference:

- `/opsx-propose` loads the block at its context step (step 2), before any planning decision and before the before-propose branch gate — the prompt's natural firing point.
- `/opsx-new` has no context step; the block arrives inside the per-artifact instructions payload (step 5), before the workflow stops at step 6 having authored nothing and cut nothing.
- `/opsx-continue` receives the block the same way (instructions payload) but is outside the reminder's scope: the reminder binds new and propose starts only, and the accepted residual — a no-issue new+continue flow reaching its **issue branch** cut unreminded — stays open by design.

The deadline is the branch cut, not a step number: per the change-branching capability the **issue branch** is cut ask-first from `main` before the change's first commit, most often at propose's start gate and in a new-then-continue flow at the gate before that flow's first commit. In-force ADRs: ADR-0008 (route the convention to the config layer — followed, not revisited), ADR-0003 (fenced Gherkin, validated non-strict — the delta spec follows it), ADR-0009/0012 (kit layers — untouched; no copy-list path changes). No ADR is superseded by this design.

## Goals / Non-Goals

**Goals:**

- Word the context-block addition so a new or propose workflow starting on an identifiable issue whose body lacks a parseable pinned estimate label prompts the maintainer once, before the **issue branch** is cut — linking the rubric, asking for a number, never suggesting one, never blocking.
- Pin the two checks the spec names: the named-or-linked issue test and the parse notion (a label that does not parse as the pinned format is a missing estimate).
- Pin the degenerate cases without widening the binding rule: multiple named issues, uneditable issue body, declined prompt.
- Word the `docs/measurement.md` filer-checklist note.
- Keep the change to exactly two file edits, both repo-local.

**Non-Goals:**

- No kit-owned surface changes — no issue form, no intent-prompt guidelines, no skills, no CLI-delivered command files — so no **Kit release**.
- No enforcement or gating of any kind; no changes to the measurement automation, semantics, or board.
- No reminder in `/opsx-continue`; no AGENTS.md pointer (both explicitly out of scope in the issue).

## Decisions

### D1: The context-block addition — exact wording and placement

The addition joins the `context: |` block as a new paragraph after the subagent-routing lines, matching the block's register of short imperative statements:

```text
Estimate reminder: when a new or propose workflow starts on an issue named by
number or linked in the intent, check the issue body for the pinned estimate
label — **Estimate:** N days unassisted with a decimal number; a label that
does not parse in that format counts as missing. If missing, prompt the
maintainer once before the issue branch is cut: link the rubric section of
docs/measurement.md, ask for their number, never suggest one. On their answer,
add the label to the issue body in the pinned format; if the body cannot be
edited, say so and proceed. A decline proceeds without blocking — an
unestimated change is simply unmeasured. When the label is present, proceed
silently and never surface it. No named or linked issue, no prompt.
```

Rationale: the block is applied by the workflows as a planning constraint ("apply that field before exploring the codebase or making any planning decisions"), so an imperative that names its own trigger (workflow start), its own deadline (before the branch cut), and its own stop conditions (label present, no issue, decline) is self-scheduling — no workflow step needs to change, which is what keeps the change off every kit-owned path. Alternatives rejected: a `rules:`-style per-stage entry (the `rules` map keys on artifact stages, not workflow starts, and the reminder must fire before any artifact work); an AGENTS.md pointer (explicitly out of scope — it would drag the change-branching spec's pointer enumeration).

### D2: The identifiable-issue test

An issue is identifiable when the intent names it by number (`#N`, with or without the `#`) or links it by URL. Pasted **intent material** without either is not identifiable — the reminder stays silent, per the maintainer's resolution. Degenerate case, pinned without widening: when an intent names more than one issue, the workflow prompts only when the tracked issue — the one whose number names the **issue branch** — is unambiguous (as it is when the invocation says `issue #113`); when several are named with no designated one, the workflow stays silent rather than guessing. The rule stays singular.

### D3: The parse check

The check mirrors what the automation's parser accepts — a bold `**Estimate:**`, a decimal number with a leading digit, the literal words `days unassisted` — because a label the parser would skip is worth reminding on even when text is present. The workflow checks the shape by reading the body; it does not run `tools/enhancement_factors.py`. A body carrying `**Estimate:** 2.5 days unassisted` is present-and-parseable: silent. A body carrying `Estimate: 2.5 days` (no bold), `**Estimate:** .25 days unassisted` (no leading digit), or any other variant is missing: prompt.

### D4: The firing point per workflow

Propose fires the prompt at its context step, and the prompt resolves before the before-propose branch gate is reached — the branch is cut only after the estimate question is settled. New fires it when the instructions payload arrives (step 5), before the workflow stops; new authors nothing and cuts nothing, so the prompt still precedes any artifact work and any later branch cut in the flow that follows. Continue never fires it — the scope is new/propose starts, and the no-issue new+continue residual is accepted and recorded (proposal, council notes), not closed here.

### D5: The prompt's shape

One question, three properties: it links the rubric section (`docs/measurement.md`, "The rubric (v1)"), it asks for the maintainer's number, and it contains nothing that could influence one — no default, no range, no reference to any prior change's numbers, no crutch naming (the grill-round resolution). Decline is an explicit option. In this harness the prompt surfaces as the standard question tool with a free-form answer and a decline choice; the wording constraint binds whatever surface carries it.

### D6: Recording the answer

On an answer, the workflow appends the pinned label to the end of the issue body — the additional-sections tail, the pattern #113 and #99 both use — normalizing the number to a leading-digit decimal (`.25` becomes `0.25`) because the automation's parser requires the leading digit. Nothing else in the body changes. If the body cannot be edited (permissions, locked issue), the workflow says so and proceeds; the advisory posture implies nothing else.

### D7: The filer-checklist note

`docs/measurement.md`'s "If you file a change issue" checklist gains one short paragraph after the existing "If the maintainer did not file the issue…" paragraph, in the issue's own words:

```text
The propose workflow reminds for the estimate when the label is missing — the
last clean moment to add it.
```

The note documents the backstop; it changes no numbered step, so the measurement-document requirement's enumerated operational steps are untouched — the delta spec's purely-additive posture holds.

### The reminder flow

```mermaid
sequenceDiagram
    autonumber
    participant M as Maintainer
    participant W as New or propose workflow
    participant I as Change issue body

    W->>W: loads the config context block
    alt no issue named by number or linked in the intent
        W->>W: no prompt, proceeds
    else an issue is identifiable
        W->>I: reads the body, checks for the pinned label
        alt the label parses in the pinned format
            W->>W: proceeds silently, never surfaces the estimate
        else the label is missing or malformed
            W->>M: prompts once — links the rubric, asks for a number, suggests none
            alt the maintainer answers
                M->>W: gives their number
                W->>I: adds the pinned label on the maintainer's behalf
            else the maintainer declines
                M->>W: declines to estimate
                W->>W: proceeds without blocking — the change is simply unmeasured
            end
            Note over W: the issue branch is cut only after the prompt resolves
        end
    end
```

- Boundaries: the reminder lives entirely in the repo-local config context block; the workflows, the issue body, and the measurement automation are read-or-edit surfaces, never modified machinery.
- Responsibilities: the workflow carries the check and the prompt; the maintainer owns the number; the automation's parser remains the sole arbiter of what counts at close time — the reminder mirrors its notion but never replaces it.
- Key relationship: the prompt resolves before the branch cut, which is what keeps the recorded value pre-Start and honest.
- Assumption: the workflows honor the context block as a planning constraint — established by the existing subagent-routing lines it joins.
- Open question: none — the residuals are accepted and recorded, not pending.

## Risks / Trade-offs

- [Prompt-level guidance depends on agent compliance] -> the same class as the existing subagent-routing discipline; the delta spec's scenarios keep the behavior observable, and the close-time advisory skip remains the unchanged safety net behind it.
- [The `/opsx-new` prompt arrives via the instructions payload, later than a literal workflow start] -> the wording binds to "before the issue branch is cut," not to a step number, and new cuts nothing — the prompt still precedes every consequential action.
- [The no-issue new+continue residual reaches an unreminded cut] -> accepted with the maintainer in the grill round and recorded in the proposal; closing it would widen the reminder into `/opsx-continue`, which the issue scopes out.
- [Context-block growth] -> one paragraph; the block stays far under the 51,200-byte validation ceiling, and the addition's trigger conditions keep it inert on every non-change interaction.
- [The reminder itself could contaminate the estimate] -> the prompt links the rubric and asks, never suggests; no crutch naming; the number and the judgment stay the maintainer's.

## Migration Plan

Two file edits — the `openspec/config.yaml` context block and the `docs/measurement.md` filer checklist — landing as this change's implementation, plus the archive-time spec sync that folds the delta requirement into the main spec. No automation to deploy, no ordering, no data migration. Rollback is reverting the two edits. The reminder takes effect on the first new or propose workflow run after the implementation merges.

## Open Questions

None requiring ADR supersession: ADR-0008 is followed (the convention routes to the config layer), ADR-0003 is unaffected (the delta spec is fenced Gherkin under non-strict validation), and the kit-layer ADRs (0009, 0012) are untouched because no kit path changes. The accepted residuals are recorded here and in the proposal, not open.
