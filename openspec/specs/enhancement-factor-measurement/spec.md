# Enhancement Factor Measurement Specification

## Purpose

Defines per-change measurement of the workflow's agent-assistance enhancement — the maintainer's unassisted baseline estimate and its pinned recording rules, the impl-factor, delivery-factor, and review-latency derivations in working days with their exclusions and caps, the public project board's six measurement fields, the deterministic push, close, and weekly-sweep automation that records Start and writes the metrics with an advisory-only failure posture, and the measurement document and glossary entries that make the numbers interpretable.

## Requirements

### Requirement: The maintainer records an unassisted baseline estimate at issue filing
The estimate SHALL be the maintainer's **unassisted baseline estimate** — the duration the change would take without agent assistance — recorded in the issue's **intent material** at filing, before agent involvement in the issue's substance, as a labeled value in the existing optional labeled-sections field in the pinned format `**Estimate:** N days unassisted`. Whoever opens the issue, the estimate SHALL be the maintainer's, added before work starts; it SHALL NOT be revised after work starts, and the rubric that produces it SHALL be applied identically for every issue — consistency, not accuracy, is the requirement. The issue form and the intent-prompt guidelines SHALL remain unchanged: the estimate rides the existing optional field, and its format guidance lives in the measurement document.

#### Scenario: The estimate is recorded at filing

```gherkin
Given a change issue at filing, before any agent involvement in its substance
When the maintainer judges the unassisted baseline with the documented rubric
Then the issue body carries the labeled value **Estimate:** N days unassisted in its optional labeled-sections field
```

#### Scenario: The estimate is the maintainer's regardless of filer

```gherkin
Given a change issue opened by a contributor other than the maintainer
When the maintainer adds the estimate before work starts
Then the recorded estimate is the maintainer's unassisted baseline
And the issue form and the intent-prompt guidelines are unchanged
```

#### Scenario: The estimate stands after work starts

```gherkin
Given a change issue whose issue branch has been cut
When the change completes and its metrics are computed
Then the estimate the computation uses is the value recorded at filing
```

### Requirement: Three metrics derive from lifecycle timestamps
The automation SHALL derive three metrics per completed change: the **impl factor** — the estimate divided by working days from Start to the implementation pull request's opening; the **delivery factor** — the estimate divided by working days from Start to issue close; and the **review latency** — working days between the implementation pull request's opening and its merge. The implementation pull request SHALL be the apply-phase `<issue>-apply-<change>` pull request, not the planning pull request, and where more than one exists, the earliest opened SHALL be the boundary.

#### Scenario: The impl factor spans Start to the apply-phase pull request's opening

```gherkin
Given a change with a 4-day estimate and a Start one working day before its implementation pull request opened
When the metrics are computed on issue close
Then the Impl factor field reads 4
```

#### Scenario: The delivery factor spans Start to issue close

```gherkin
Given a change with a 4-day estimate and an issue closed two working days after Start
When the metrics are computed
Then the Delivery factor field reads 2
```

#### Scenario: The review latency is pure human time

```gherkin
Given an implementation pull request opened one working day after Start and merged three working days after Start
When the metrics are computed
Then the Review latency field reads 2
```

#### Scenario: The planning pull request is never the boundary

```gherkin
Given a change whose planning pull request opened before its apply-phase pull request
When the impl factor is computed
Then the span ends at the apply-phase pull request's opening
```

### Requirement: Start is recorded once, at the issue branch's first push
The board's Start date SHALL be recorded when the change's **issue branch** is first pushed: the repository SHALL carry a push-triggered repo-local workflow, `.github/workflows/enhancement-factors-start.yml` — never part of the **workflow scaffolding** — that acts only on branches named `<issue-number>-<change-slug>` and sets Start from the push event. An already-set Start SHALL NOT be updated. The weekly reconciliation sweep SHALL backfill a missing Start from the branch's earliest commit.

#### Scenario: The first push records Start

```gherkin
Given issue #42's change running on the issue branch 42-add-data-catalog
When the branch's first push arrives
Then the board's Start date is set to that push
```

#### Scenario: Later pushes never move Start

```gherkin
Given a change whose Start date is already set
When further pushes arrive on the issue branch
Then the Start date is unchanged
```

#### Scenario: The sweep backfills a missed Start

```gherkin
Given a completed change whose Start date was never set
When the weekly sweep runs
Then Start is backfilled from the issue branch's earliest commit
And the metrics are computed against it
```

### Requirement: Metric computation is deterministic and event-driven
The repository SHALL carry a repo-local advisory workflow, `.github/workflows/enhancement-factors.yml` — never part of the **workflow scaffolding** — that computes and writes every metric field when an issue closes, and a weekly reconciliation sweep, in the same workflow, that backfills anything a close event missed. No agent or manual step SHALL be required for any measurement value to exist.

#### Scenario: An issue close computes everything

```gherkin
Given an issue closed as completed with an estimate and a Start date
When the close event's workflow runs
Then every metric field is written on the board
And no agent or maintainer ran anything to make it happen
```

#### Scenario: The weekly sweep backfills a missed close

```gherkin
Given an issue that closed while the compute workflow was disabled
When the weekly sweep runs
Then the issue's metric fields are backfilled
```

### Requirement: Working days, exclusions, and caps
Durations SHALL be computed in working days, Monday through Friday. An issue closed as `not planned` SHALL receive no factor values. Written factor values SHALL be capped at the threshold the design records, so a single-issue outlier cannot distort board aggregates. The **factor band** single-select SHALL carry the options `<1x`, `1-2x`, `2-4x`, `4-8x`, `8x+`, and the automation SHALL set it from the impl factor.

#### Scenario: Weekend days contribute nothing

```gherkin
Given a change whose Start-to-close span covers a Saturday and Sunday
When durations are computed
Then the weekend days count as zero working days
```

#### Scenario: A not-planned closure receives no values

```gherkin
Given an issue closed as not planned
When the close event's workflow runs
Then no factor values are written for it
```

#### Scenario: A pathological factor is capped

```gherkin
Given a change whose computed impl factor exceeds the cap threshold
When the value is written
Then the written value equals the cap
And its factor band is 8x+
```

### Requirement: Failures are advisory only
A failed or missing computation MUST NOT block the issue, its pull requests, or the archive. A missing estimate, a missing credential, or data that does not resolve MUST be a graceful skip with an advisory annotation at most — no values written, no failing check status — and the workflows' checks MUST NOT be made required statuses in branch protection.

#### Scenario: A missing estimate skips without values

```gherkin
Given an issue closed with no estimate label in its body
When the close event's workflow runs
Then no factor values are written
And an advisory annotation notes the missing estimate
And the issue's closure, its pull requests, and the archive are unaffected
```

#### Scenario: A missing credential skips gracefully

```gherkin
Given a repository where the project-writing secret is not configured
When the workflows run
Then each run completes with an advisory annotation about the missing credential
And no failing status appears on any issue or pull request
```

### Requirement: The board carries the measurement fields with public visibility
The project board SHALL carry six measurement fields — a Start date (Date), Estimate days (number), Impl factor (number), Delivery factor (number), Review latency (number), and a Factor band (single select) — every one Public visibility on the public board, and SHALL NOT carry a Target date field: the estimate is an explicit number, not a date.

#### Scenario: An anonymous reader sees the measurements

```gherkin
Given the public board with measured changes
When an anonymous reader opens it
Then the six measurement fields and their values are visible
```

#### Scenario: No Target date field exists

```gherkin
Given the board's field list as configured
When a reader looks for a Target date field
Then none exists
```

### Requirement: Project writes use the shared repository-secret credential
The measurement workflows' project-writing calls MUST NOT use `GITHUB_TOKEN`, which is repository-scoped and cannot access Projects; they SHALL run as the same repository secret the project-inheritance workflow uses, per ADR-0019. Every action the workflows use MUST satisfy the DUNE organization's Actions policy — DUNE-owned, GitHub-created, or allowlisted.

#### Scenario: The workflows share the project-writing credential

```gherkin
Given the repository's project-writing secret as provisioned for project inheritance
When the measurement workflows authenticate
Then they run as that same repository secret and never as GITHUB_TOKEN
```

#### Scenario: The workflows use no action outside the policy

```gherkin
Given the repository's Actions policy permits only DUNE-owned, GitHub-created, or allowlisted actions
When the workflow files are inspected
Then every action they name satisfies the policy
```

### Requirement: The measurement document defines the measurement
`docs/measurement.md` SHALL define the measurement so a contributor or maintainer can read it cold: the purpose of the measurements; where they sit in the change lifecycle; the unassisted-baseline estimation rubric with its session-counting and reference-class crutches; each metric's derivation — formulas, working-day math, exclusions, caps; the interpretation guidance — per-iteration medians over per-issue values, bands over raw numbers; the definition of every measurement term; where to view the collected data; and the operational steps each actor takes — the filer's estimate recording, the maintainer's provisioning of board fields, the project-writing credential, the compute workflow, and Insights — with the missing-step behavior: advisory failure, no values written.

#### Scenario: A cold reader understands the measurement

```gherkin
Given a contributor who has not read the issue thread
When they open the measurement document
Then they find the purpose, the rubric, each metric's derivation, the interpretation guidance, every term defined, and where to view the data
```

#### Scenario: The document states the missing-step behavior

```gherkin
Given the measurement document's operational steps
When a reader asks what happens when one is missing
Then the document states the advisory failure: no values written, nothing blocked
```

### Requirement: The measurement terms are glossed
`glossary/domain.md` SHALL carry entries for **unassisted baseline estimate**, **impl factor**, **delivery factor**, **review latency**, and **factor band**, with definition, use-when, and avoid guidance.

#### Scenario: A reader finds the terms glossed

```gherkin
Given the glossary as delivered by this change
When a reader encounters a measurement term in the measurement document or on the board
Then glossary/domain.md defines the term with use-when and avoid guidance
```

### Requirement: Insights chart the trend over closed dates
The board's Insights SHALL chart completed changes over its `Time` axis — no Iteration field is created — and SHALL count issues per factor band. The charts cannot aggregate a number field over time, so the average-factor trend is read from the board's per-issue Impl factor values, under the measurement document's interpretation guidance.

#### Scenario: The maintainer reads the trend

```gherkin
Given a board carrying measured changes
When the maintainer opens Insights
Then completed changes are charted over the Time axis
And issue counts appear per factor band
```

### Requirement: The divergence manifest records the measurement automation
`docs/maintainer.md`'s divergence manifest SHALL record the measurement workflows and the compute tool as repo-local maintainer automation that never ships in the **workflow scaffolding**, and its Project-Writing Credential section SHALL document the credential the measurement shares with project inheritance.

#### Scenario: A maintainer finds the automation in the manifest

```gherkin
Given the divergence manifest in docs/maintainer.md
When a maintainer looks for the measurement workflows and tool
Then a row records them as repo-local maintainer automation that never ships in the workflow scaffolding
```

### Requirement: The new and propose workflows remind for the unassisted baseline estimate at workflow start
The start of a new or propose workflow on an identifiable issue — one named by number or linked in the **intent material** — SHALL check the issue body for the pinned estimate label and, when the body lacks it, prompt the maintainer once for their **unassisted baseline estimate** before the change's **issue branch** is cut. A body whose estimate text does not parse as the pinned format — absent or malformed — SHALL be treated as lacking the label, the same notion the measurement automation applies. The prompt SHALL link the rubric section of `docs/measurement.md`, SHALL ask for the maintainer's number, and SHALL NOT suggest or influence one. On the maintainer's answer, the workflow SHALL record the number in the pinned label in the issue body; when the body cannot be edited, the workflow SHALL say so and proceed. A decline SHALL proceed without blocking — an unestimated change is simply unmeasured. When the body carries a parseable pinned label, the workflow SHALL proceed silently and SHALL NOT surface the estimate. When no issue is identifiable from the intent, no reminder SHALL fire. The reminder instruction SHALL live in the `openspec/config.yaml` context block — the repo-local injection point, never part of the **Workflow scaffolding** — and no kit-owned path SHALL change: the issue form, the intent-prompt guidelines, and the vendored skills stay untouched. The measurement document's filer checklist SHALL record the reminder as the last clean moment to add the label.

#### Scenario: A missing estimate label prompts once before the branch cut

```gherkin
Given a propose workflow starting on an issue whose body lacks the pinned estimate label
When the workflow reaches its estimate check
Then the maintainer is prompted once for their unassisted baseline estimate
And the prompt precedes the cutting of the issue branch
```

#### Scenario: An existing estimate is never surfaced

```gherkin
Given a new or propose workflow starting on an issue whose body carries the pinned estimate label
When the workflow reaches its estimate check
Then the workflow proceeds silently
And the estimate is never surfaced to the maintainer
```

#### Scenario: A malformed label counts as missing

```gherkin
Given a propose workflow starting on an issue whose estimate text does not parse as the pinned label
When the workflow reaches its estimate check
Then the maintainer is prompted for their unassisted baseline estimate
```

#### Scenario: The prompt links the rubric and suggests no number

```gherkin
Given the estimate reminder prompting the maintainer
When the maintainer reads the prompt
Then it links the rubric section of the measurement document
And it asks for the maintainer's number
But it suggests no number
```

#### Scenario: The maintainer's answer is recorded in the pinned label

```gherkin
Given the estimate reminder prompting the maintainer
When the maintainer answers with their number
Then the issue body carries the pinned estimate label with the maintainer's number
```

#### Scenario: A decline proceeds without blocking

```gherkin
Given the estimate reminder prompting the maintainer
When the maintainer declines to estimate
Then the workflow proceeds without blocking
And the change is simply unmeasured
```

#### Scenario: An uneditable issue body never blocks

```gherkin
Given the estimate reminder and the maintainer's answer
When the issue body cannot be edited
Then the workflow says so and proceeds
And nothing blocks the change
```

#### Scenario: No identifiable issue, no reminder

```gherkin
Given a new workflow starting from an intent that names no issue and links none
When the workflow reaches its estimate check
Then no reminder fires
```

#### Scenario: The reminder rides the repo-local context block

```gherkin
Given the reminder instruction as delivered
When its carrier paths are inspected
Then it lives in the openspec config context block
And the issue form, the intent-prompt guidelines, and the skills are unchanged
```

#### Scenario: The filer checklist records the last clean moment

```gherkin
Given the measurement document's filer checklist
When a filer reads it before filing a change issue
Then it records that the propose workflow reminds for the estimate when the label is missing
And it names that moment the last clean one to add the label
```
