## Why

The enhancement measurement has exactly one manual step — the maintainer's **unassisted baseline estimate**, recorded in the issue's **intent material** at filing as a labeled value in the pinned `**Estimate:** N days unassisted` format — and nothing in the lifecycle surfaces it. The estimate is the yardstick both factors divide by; an issue that reaches close without one is simply unmeasured, and the skip is invisible until it is unrecoverable: the close workflow's advisory annotation lands at close time, long after the window for an honest estimate has shut, because a value added late is agent-aware — and agent-aware estimates are the calibration failure the measurement exists to avoid. The habit currently rides the filer's memory alone, and the record shows the memory failing: of the measured lifecycle's closes before the maintainer raised the forgotten-estimate worry on 2026-12-29, both — #91, the measurement's own founding change, and #110 — advisory-skipped unmeasured for a missing estimate label. Two of two is not yet a trend, but it is the failure mode operating on the very change that built the measurement. The counterexample shows the fix's moment precisely: #99 received its estimate (2.5 days) by hand at propose start — the exact moment this change mechanizes. (Issue #113 itself carried its estimate — 0.25 days — at filing; the change practices the habit it mechanizes.)

Why the start of the new/propose workflows is that moment: per `docs/measurement.md`'s lifecycle-boundary table, Start is the first push of the change's **issue branch**, and per the change-branching capability that branch is cut ask-first from `main` before the change's first commit — most often at the propose workflow's start, and in a new-then-continue flow at the gate before that flow's first commit. Whenever the cut arrives, "before work starts" ends with it: before the cut the estimate can still be added cleanly; after it, the no-revision rule makes any late value dishonest, and the data point is lost — an unmeasured close cannot be backfilled, because the only honest time to judge the unassisted duration is before the work exists. The start of the new/propose workflows is therefore the final backstop, the last place a reminder can catch the estimate without contaminating it.

Two constraints shape the reminder absolutely. It must never suggest a number — it may link the rubric and ask for the maintainer's judgment, but the estimate is unassisted or it is worthless. And it must never block — the measurement observes the lifecycle and never alters it; every failure path is advisory, and an unestimated change is simply unmeasured. The **Kit reminder** workflow is the repo's established advisory precedent; the enhancement-factors close workflow's silent advisory skip is precisely the failure mode being addressed. The vehicle follows from ADR-0008's routing rule: the repo-local `openspec/config.yaml` context block is the designated, never-shipped injection point that already carries the subagent-routing discipline and reaches the artifact workflows — propose loads it at its context step, and the new and continue workflows receive it in the per-artifact instructions payload — not the kit-owned surfaces: the issue form and the intent-prompt guidelines, which the measurement capability's existing requirement pins unchanged, and the skills, which this change's own scope excludes. Those kit-side surfaces are #92's adopter-transfer territory. The actor is the maintainer at the new/propose workflow boundary: reminded once, the rubric one link away, free to decline.

## What Changes

- An addition to `openspec/config.yaml`'s context block instructing the artifact workflows: when a new or propose workflow starts on an issue whose body lacks the pinned estimate label, prompt the maintainer once before the issue branch is cut — link the rubric section of `docs/measurement.md`, ask for their number, record the maintainer's number in the pinned label on their behalf, and proceed without blocking on a decline. The addition joins the block that already carries the project background and subagent routing; its exact wording is design's.
- A short note in `docs/measurement.md`'s filer checklist documenting the reminder: the propose workflow reminds you when the label is missing — the last clean moment to add it.

The binding rules, resolved with the maintainer:

- The reminder fires only when an identifiable issue's body lacks the pinned `**Estimate:** N days unassisted` label; when the label exists, the workflow proceeds silently and never surfaces it.
- The reminder links the rubric and asks for the maintainer's number; the agent never suggests or influences one, and the reminder does not name the reference-class crutch (or any crutch) explicitly — the doc carries the method, the reminder carries the trigger, and quoting one crutch would tilt the judgment.
- On the maintainer's answer, the label is added to the issue body; if the body cannot be edited, the workflow says so and proceeds — the advisory posture implies nothing else.
- A decline proceeds without blocking: an unestimated change is simply unmeasured, per the advisory posture. Nothing blocks, ever.
- The prompt occurs before the issue branch is cut — before work starts.
- When `/opsx-new` starts and no issue is identifiable from the intent (no `#N`, no link), the reminder does not fire — the check is defined on the issue body, and there is no body to check; the propose-start reminder remains the binding backstop. The residual is accepted and recorded honestly: a change that enters via `/opsx-new` with no identifiable issue and never runs propose reaches its issue-branch cut unreminded.

No breaking changes: the change adds prompt-level guidance to an existing injection point and a note to an existing document. No lifecycle gate moves, no automation changes, and nothing that exists today behaves differently except the maintainer being asked a question they are free to decline.

Decisions deliberately left open for design.md: the exact context-block wording — including how it words the two checks the delta spec pins, the parse notion the automation already applies (a label that does not parse as the pinned format is a missing estimate) and the named-or-linked issue test; what the workflow does when an intent names more than one issue — the binding rule is singular, and design pins the degenerate case without widening it; and the exact firing point within each workflow — propose loads the context block at its context step, while new and continue receive it in the per-artifact instructions payload, so the prompt's earliest moment differs by workflow while staying before any branch cut.

Out of scope: kit-side integration of the estimate habit (form field, guidelines-doc section, skill) — #92's adopter-transfer territory; any enforcement or gating — the estimate stays advisory-only, nothing ever blocks on a missing estimate; changes to the measurement semantics, the automation, or the board; and an AGENTS.md pointer for agent-authored issues — it would drag the change-branching spec's pointer enumeration along, and the propose-start backstop covers the gap.

## Capabilities

### New Capabilities

None — this change modifies an existing capability.

### Modified Capabilities

- `enhancement-factor-measurement`: the reminder is estimate-capture machinery — it mechanizes the capability's own requirement that the maintainer record the **unassisted baseline estimate** before work starts, building within #91's estimate-carrier decision (the label rides the issue body's optional field; the requirement already pins the issue form and the intent-prompt guidelines unchanged). It changes no branching behavior and no issue authoring: the change-branching capability is untouched — the reminder merely speaks before its branch cut. The delta adds one requirement — the propose/new-start estimate reminder — with observable rules:
  - the reminder fires only when an identifiable issue's body lacks the parseable pinned label; when the label exists, the workflow proceeds silently and never surfaces it — surfacing invites revision
  - the reminder links the rubric section of the measurement document and asks for the maintainer's number; it never suggests or influences one
  - on the maintainer's answer, the label is added to the issue body; if the body cannot be edited, the workflow says so and proceeds — never blocking
  - a decline proceeds without blocking — an unestimated change is simply unmeasured; nothing ever blocks on a missing estimate
  - the prompt occurs before the issue branch is cut — before work starts, before the no-revision rule freezes the value
  - when no issue is identifiable from the intent, no reminder fires
  - the reminder rides the `openspec/config.yaml` context block — the repo-local, never-shipped injection point — and no kit-owned path changes
  - the new requirement also names the measurement document's filer-checklist note — the reminder recorded as the last clean moment to add the label — leaving the existing measurement-document requirement unmodified; the delta is purely additive

  The capability's existing requirements — the pinned recording rules, the advisory failure posture, the automation — are unchanged.

## Impact

**Repo-local (nothing on the kit copy list):**

- `openspec/config.yaml` — the context-block addition; the file is the manifest's `never-touch` class, written by the adopter only, never bundled or installed — never part of the **workflow scaffolding**.
- `docs/measurement.md` — the filer-checklist note; the document is the repo-local measurement doc, off the copy list.
- `openspec/specs/enhancement-factor-measurement/spec.md` — the delta's new requirement lands here at archive.
- `openspec/changes/remind-for-estimate-at-workflow-start/` — this change's own artifacts.

**Kit-shipped:**

- None, so no **Kit release** should result and there is no version bump: no copy-list path changes. The issue form (`.github/ISSUE_TEMPLATE/`), the intent-prompt guidelines (`docs/intent-prompt-guidelines.md`), and the vendored skills stay untouched — the first two pinned unchanged by the measurement capability's existing requirement, the skills excluded by this change's own scope and the manifest's kit ownership — as do the CLI-delivered `/opsx` command files. #92 owns the kit-side integration of the estimate habit, and #76 is the in-flight form change the carrier decision avoided. ADR-0008's routing rule keeps this convention in the config layer, and the schema stays unforked.
