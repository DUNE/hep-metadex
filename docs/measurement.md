# Enhancement Measurement

How HEP Metadex measures, per change, the productivity enhancement its
agent-assisted workflow provides — the estimates, the metrics, the automation
that writes them, and how to read the results. The measurement observes the
change lifecycle; it never alters it, and a failed or missing computation
blocks nothing.

## Purpose

The repo's design and development workflow is agent-assisted end to end —
explore, propose, apply, archive — and the honest question is what that
assistance is worth. An `estimate / actual` ratio answers it only when the
estimate is a fixed yardstick: the maintainer's **unassisted baseline
estimate**, the duration the change would take without the agent, judged the
same way every time. The estimate is therefore made by the maintainer at issue
filing, before agent involvement in the issue's substance, and never revised
after work starts — whoever is graded does not set the target.

Consistency, not accuracy, is the requirement. A systematically optimistic
rubric still yields a valid trend, because every factor is a ratio against the
same yardstick. Estimates made agent-aware (after exploring with the agent) or
by the agent itself would calibrate toward 1x over a few months and quietly
turn the metric into planning accuracy, which converges to 1 and dies.

## Where the measurements sit in the lifecycle

The lifecycle gates ([usage.md](usage.md), the `change-branching` capability)
already produce every boundary, and GitHub timestamps them:

| Boundary | Recorded by | Used for |
|---|---|---|
| **Start** | the first push of the change's **issue branch** `<issue-number>-<change-slug>` | the beginning of every span |
| Implementation PR opening | the apply-phase `<issue>-apply-<change>` pull request — never the planning PR | the end of the impl-factor span; the beginning of review latency |
| Implementation PR merge | the same pull request | the end of review latency |
| Issue close | the archive phase's `Closes #N` commit | the end of the delivery-factor span |

The automation sets Start once, from the first push, and never updates it.
When several apply-phase pull requests exist, the earliest-opened one that
merged is the boundary.

## The estimate: the unassisted baseline

The maintainer records the estimate in the issue's **intent material** at
filing — in the issue body's optional labeled-sections field, in the pinned
format:

```text
**Estimate:** N days unassisted
```

Whoever opens the issue, the estimate is the maintainer's, added before work
starts; it is never revised after work starts. The automation parses the label
at computation time and treats anything else as a missing estimate (no values
written — see [When a step is missing](#when-a-step-is-missing)).

### The rubric (v1)

Gut-feel estimates are hard even at the baseline level, so the rubric replaces
intuition with decomposition: walk the change as if doing it entirely alone
and sum five unassisted phases in quarter-day steps.

1. **Locate & absorb** — find and read the relevant code and specs.
2. **Design** — approach, edge cases, false starts.
3. **Implement** — type all the code and tests.
4. **Debug & iterate** — make it green alone.
5. **Document & tidy** — finish the docs and clean up.

Two crutches where decomposition stalls:

- **Count focused working sessions** of roughly 2–3 hours instead of abstract
  durations — "three focused sessions" is easier to judge honestly than "six
  hours".
- **Anchor on the reference class** — the most recent similar change's actual
  duration. The board's own history is the calibration set.

The floor is **0.25 days**. The rubric is applied identically for every issue;
that sameness is what makes the trend meaningful.

## The metrics

| Metric | Formula | Meaning |
|---|---|---|
| **Impl factor** | estimate ÷ working days from Start to the implementation PR opening | the honest agent-assisted build-speed number — its span is the same work the rubric estimates |
| **Delivery factor** | estimate ÷ working days from Start to issue close | the "so what" number — includes review latency and archive bookkeeping |
| **Review latency** | working days between the implementation PR opening and its merge | pure human time — a context series, not a factor |

### Working days

Durations are computed in working days, Monday through Friday, on UTC
calendar dates, counting the weekdays in the half-open span `[start, end)` —
elapsed working days. A same-day span counts 0 and floors at **0.25 days**
(matching the rubric's quarter-day steps); Friday to Monday counts 1; a span
covering a weekend gets nothing for the weekend. There is no holiday
calendar: consistency over precision — a calendar dependency would make the
yardstick drift by jurisdiction.

### Capping and the factor band

Written factor values cap at **16** so a single-issue outlier cannot distort
board aggregates. The **factor band** single-select — `<1x`, `1-2x`, `2-4x`,
`4-8x`, `8x+` — is set from the impl factor (the enhancement measurement
proper; the delivery factor deliberately mixes in human latency), so a capped
value still lands in `8x+`. Review latency is written as a raw number, never
banded.

### Exclusions

An issue closed as `not planned` receives no factor values. An issue without
a parseable estimate receives no values. Issues that never grow an issue
branch never join the board by automation and are never measured.

## Reading the data

- **Per-iteration medians over per-issue values.** An outlier cannot move a
  median; a single 16x quarter should not read as a regime change. On the
  board, "iteration" means the close-month bucket — group the per-issue
  values by the month the changes closed, in a table view sorted by
  `Closed`; there is no Iteration field to maintain.
- **Bands over raw numbers.** The band distribution is the trend shape;
  individual factors are context, not verdicts.
- **Read review latency alongside the factors.** A falling delivery factor
  with rising review latency means the pipeline queues, not that the
  assistance degraded — the gates, not the agent, are the constraint.
- **Impl factor is the enhancement headline**; the delivery factor is the
  delivered-value view. When they diverge, review latency explains the gap.

## Where to view the data

The [HEP Metadex board](https://github.com/orgs/DUNE/projects/43) — the public
GitHub Projects board, project #43 — carries every measurement as item fields
(Start date, Estimate days, Impl factor, Delivery factor, Review latency,
Factor band), all Public visibility, and the Insights charts described below.
The board is surfaced from this site's project pages.

## Operating the measurement

### If you file a change issue

1. Before any agent involvement in the issue's substance, judge the
   unassisted baseline with the rubric above.
2. Record it in the issue body — the optional labeled-sections field — in the
   pinned format: `**Estimate:** N days unassisted`.
3. Never revise it after work starts.

If the maintainer did not file the issue, they add the estimate before work
starts; an issue that reaches close without one simply is not measured.

The propose workflow reminds for the estimate when the label is missing —
the last clean moment to add it.

### If you maintain the board

**Fields** — create six fields on project #43 with the board's `+` →
**New field** (`gh project field-create` where it covers the type).
Project fields carry no visibility setting: on a public board they are
visible to anyone who can view the project, which meets the measurement's
public-visibility requirement. Do not create them as organization-level
issue fields — those default to Restricted visibility and do not display
on public projects until each is flipped to Public (org Settings →
Planning → Issue fields):

| Field | Type | Notes |
|---|---|---|
| Start date | Date | set once by automation, never updated |
| Estimate days | Number | the parsed estimate |
| Impl factor | Number | capped at 16 |
| Delivery factor | Number | capped at 16 |
| Review latency | Number | raw working days |
| Factor band | Single select | `<1x`, `1-2x`, `2-4x`, `4-8x`, `8x+` |

Do **not** create a Target date field — the estimate is an explicit number,
not a date.

**Insights** — configure two charts (GitHub's chart X-axis offers no date
fields and its Time axis counts items only, so the average itself is read
from the board, not charted): completed changes over the `Time` axis —
Layout Column, X-axis `Time`, Y-axis `Count of items`, filter
`is:issue reason:completed`, date range widened — and a count of issues
per Factor band. The average-factor trend is read from a table view
sorted by `Closed` with the `Impl factor` column: the per-issue values
are the trend data, and the per-iteration medians above are computed
from them.

**Credential** — the workflows write to Projects as the `PROJECTS_PAT`
repository secret, shared with the project-inheritance workflow and never
`GITHUB_TOKEN` ([ADR-0019](../adr/0019-authenticate-project-writes-with-a-repository-secret-pat.md);
setup and rotation in the [maintainer guide](maintainer.md)'s
Project-Writing Credential section).

**Workflows** — two repo-local, advisory-only workflows carry the
measurement, and their checks must never be made required in branch
protection:

- `.github/workflows/enhancement-factors-start.yml` — on every branch push
  except `main`, records Start from the push when the ref matches the issue
  branch shape.
- `.github/workflows/enhancement-factors.yml` — on every issue close,
  computes and writes the metrics; a weekly sweep backfills anything a close
  event missed, including Start.

### When a step is missing

Every failure path is advisory: a missing estimate, a missing credential, a
missing board field, or an unresolvable boundary writes no values, posts a
`::warning` annotation on the workflow run, and exits green. The issue, its
pull requests, and the archive are never blocked. The weekly sweep retries
what it can; what a run names in its annotation is exactly what to fix.

## Terms

The measurement terms are glossed in the [domain glossary](../glossary/domain.md):

- **Unassisted baseline estimate** — the fixed yardstick: the maintainer's
  estimate of the unassisted duration, recorded at filing, never revised.
- **Impl factor** — estimate ÷ working days Start → implementation PR
  opening; the build-speed number the Factor band keys on.
- **Delivery factor** — estimate ÷ working days Start → issue close; the
  delivered-value number including review latency.
- **Review latency** — working days between the implementation PR opening and
  its merge; pure human time.
- **Factor band** — the `<1x` … `8x+` single-select bucket set from the impl
  factor.

---

Provenance: the measurement semantics, the three-metric split, and the board
decisions come from the explore-mode investigation recorded in
[issue #91](https://github.com/DUNE/hep-metadex/issues/91); the credential
strategy is [ADR-0019](../adr/0019-authenticate-project-writes-with-a-repository-secret-pat.md).
