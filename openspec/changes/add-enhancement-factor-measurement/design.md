## Context

The change lifecycle already produces every timestamp the measurement needs, and GitHub records them: the **issue branch** `<issue-number>-<change-slug>` is cut from `main` before a change's first commit (Start), the apply-phase `<issue>-apply-<change>` pull request opens and merges (implementation and review boundaries), and the issue closes on archive (delivery). The board — DUNE org project #43, public — carries only default fields today; Projects has no computed fields, so every measurement value must be written by automation. The API path and credential are settled by #80 and ADR-0019: `GITHUB_TOKEN` cannot write Projects; the `PROJECTS_PAT` repository secret (classic PAT, `repo` + `project` scopes) is provisioned, consumed as `GH_TOKEN`, and ADR-0019 records this change as the second sharer. Two repo-local patterns constrain the shape: **Project inheritance** (zero actions, payload-only, advisory-only, env-carried untrusted values) and the agent-pin-gate pair (`actions/checkout` at the unified pin, preinstalled `python3`, a stdlib-only `tools/*.py` with a `*_test.py` suite run through the **maintainer toolchain**). The **documentation site** builds `docs/` in place; `tools/docs_site.py` derives the staging config from the committed `zensical.toml` nav, so a new docs page flows into the strict build by adding one nav entry.

In-force ADRs that constrain this design: ADR-0003 (fenced-Gherkin spec deltas), ADR-0005 (host-conditional `.github/` automation), ADR-0006 (Python/uv repo-local toolchain), ADR-0007/0013/0014 (docs site, in-place build, staging derives its nav), ADR-0008 (kit-layer routing — repo-local automation, no kit redistribution), ADR-0009/0010 (kit release discipline — not triggered, no kit-owned path changes), ADR-0011 (unified checkout pin — both workflows adopt `actions/checkout@v7`), ADR-0017 (project name in prose), ADR-0019 (shared project-writing credential).

Container view — two repo-local workflows, one shared secret, one tool, one named board:

```mermaid
flowchart LR
    PUSH["push event<br/>(ref + head commit in the payload)"]
    CLOSE["issue closed event<br/>(issue number + body in the payload)"]
    CRON["weekly schedule"]
    subgraph REPO["hep-metadex repository"]
        START["enhancement-factors-start.yml<br/>(push-triggered)"]
        METRICS["enhancement-factors.yml<br/>(close + weekly sweep)"]
        TOOL["tools/enhancement_factors.py<br/>(stdlib-only compute + writes)"]
        SEC["PROJECTS_PAT secret<br/>(shared with project inheritance, ADR-0019)"]
    end
    API["GitHub GraphQL API"]
    %% "#35;" is the mermaid entity for a literal # — a bare "#43" breaks the parser
    BOARD["Projects board #35;43<br/>(six new Public fields)"]
    PUSH --> START
    CLOSE --> METRICS
    CRON --> METRICS
    START -->|"checkout @v7 + preinstalled python3<br/>mode: start"| TOOL
    METRICS -->|"checkout @v7 + preinstalled python3<br/>mode: compute / sweep"| TOOL
    SEC -.->|"GH_TOKEN"| TOOL
    TOOL -->|"read: issue, PRs, item fields<br/>write: fields, add item if absent"| API
    API --- BOARD
```

- Boundaries: everything is repo-local maintainer automation; nothing ships in the **workflow scaffolding**, and a full clone without the secret runs and advisory-skips green.
- Responsibilities: events supply boundaries (push, close, schedule); the tool owns all computation and API I/O; the board is the only persisted state — the tool holds no state of its own.
- Key relationship: the board is named (project #43 and its field names are constants in the tool), unlike project inheritance's runtime resolution — factor values have exactly one home, and field writes need stable field names.
- Assumptions: the estimate label is written once by the maintainer and not revised; the apply-phase PR branch follows the documented `<issue>-apply-<change>` pattern; the PAT retains board write access.

## Goals / Non-Goals

**Goals:**

- Every completed change carries impl factor, delivery factor, review latency, estimate days, and factor band on the public board — computed by automation alone, with no agent or manual step anywhere in the loop.
- The yardstick stays fixed: the maintainer's **unassisted baseline estimate**, recorded at filing in the pinned format, parsed — never prompted or revised — by the automation.
- Advisory-only posture inherited from the kit-reminder/project-inheritance line: no skip, failure, or missing prerequisite can fail a check, block an issue, its pull requests, or the archive.
- A cold-readable measurement document plus glossary entries, so the numbers on the board are interpretable without the issue thread.
- Working-day math and derivation logic that is unit-tested, not trusted.

**Non-Goals:**

- Kit packaging or adopter transfer (#92, gated on this change); any kit-owned file change or kit release.
- Measuring human hands-on time, session logging, or time tracking; agent-generated or agent-revised estimates; planning-accuracy metrics.
- Cross-repository aggregation; lifecycle-gate changes (the measurement observes boundaries, it does not enforce them).
- Automating board field creation or Insights configuration (Projects lacks an API for Insights; both are manual maintainer steps documented in the measurement doc).

## Decisions

**1. Three independent metrics, each resolving on its own.**
Impl factor = estimate ÷ working days Start→implementation-PR opening; delivery factor = estimate ÷ working days Start→issue close; review latency = working days implementation-PR opening→merge. Each metric resolves independently and is written when computable; a metric whose boundary does not resolve is advisory-skipped alone rather than poisoning the others. The implementation PR is the earliest-opened pull request whose head branch matches `<issue>-apply-*` and that merged; if the earliest opened closed unmerged, the earliest merged applies. The planning PR is never a boundary. Alternative — aggregate all apply-PRs (summed review latency) — rejected for v1: single-PR changes are the norm here, and the first genuine multi-increment change can prompt a documented revision (Open Questions).

**2. Working-day math: UTC dates, elapsed weekdays, 0.25 floor, 16 cap, band from impl factor.**
All timestamps reduce to UTC calendar dates. A duration counts the Monday–Friday dates in the half-open interval [start, end) — elapsed working days — so a same-day span is 0 and floors to 0.25 (matching the rubric's quarter-day steps), Friday→Monday is 1, and Monday→Wednesday is 2. Written factor values cap at 16 — one doubling above the top band edge — so a pathological outlier cannot distort Insights averages while the band still reads `8x+`. No holiday calendar: consistency, not precision, is the requirement, and a calendar dependency would make the yardstick drift by jurisdiction. The factor band and the Insights average key on the **impl factor** — the enhancement measurement proper — because the delivery factor deliberately mixes in human review latency, which the capability treats as context, not enhancement. Review latency is written as a raw number, never banded.

**3. One stdlib-only tool, two thin workflows.**
`tools/enhancement_factors.py` (with `tools/enhancement_factors_test.py`, run via `uv run` like the existing gate suites) carries three modes — `start`, `compute`, `sweep` — structured as pure compute functions (parsing, working-day math, banding, capping) over a thin GraphQL I/O layer using stdlib `urllib` with `GH_TOKEN`. The workflows only ferry events to modes: the unit tests cover the pure functions without network. Alternatives rejected: inline bash in the workflows (the #80 shape — but working-day arithmetic and multi-source resolution in bash is exactly the untestable kind of logic this measurement must not trust); `uv` in CI (no allowlisted setup action exists, and stdlib-only code needs only the runner's preinstalled `python3` — the agent-pin-gate precedent).

**4. Start setter: push-triggered, checkout at the unified pin.**
`on: push` cannot filter branch names by pattern, so the workflow triggers on every branch push except `main` (`branches-ignore`) and the tool no-ops cheaply unless the ref matches `^[0-9]+-(?!apply-)[a-z0-9][a-z0-9-]*$` — the **issue branch** shape, explicitly excluding the apply branch, which also carries a number prefix. The workflow checks out at the unified pin and runs the tool's `start` mode with the push's ref and head-commit timestamp env-carried; Start is the UTC date of that timestamp, and the write is only-if-empty, so later pushes and the later apply-branch push never move it. The setter also ensures the issue is a board member (added if absent, additive-only) so Start has somewhere to land; issues that never grow a branch never join the board by automation. Concurrency group per ref, `cancel-in-progress`, collapses the push race. Alternative rejected: a zero-action inline-bash setter (the #80 shape) — the branch classification, only-if-empty, and membership rules would then live in bash *and* in the tool's sweep backfill, two languages free to drift; one tested implementation is worth the checkout.

**5. Compute workflow: issue close plus weekly sweep in one file.**
`.github/workflows/enhancement-factors.yml` triggers on `issues: [closed]` and a weekly `schedule` cron. On close, the tool takes the issue number: closures with `state_reason: not planned` skip (no values, by rule); otherwise it parses the estimate from the issue body — first match of the pinned `**Estimate:** N days unassisted` label, parsed as a decimal in 0.25 steps, 0.25–100 sanity-bounded — reads Start from the board item (backfilling from the branch's earliest commit if empty), resolves the implementation PR, computes, and writes Estimate days, Impl factor, Delivery factor, Review latency, and Factor band. On schedule, the sweep lists board items whose issue is closed with an empty Impl factor and runs the same compute per item — backfilling anything a close event missed, including Start. The branch's earliest commit is derived via the commits API (count, then last page, earliest committer date) — the same semantics as the push path. The issue body is untrusted input that never leaves Python: no shell interpolation exists anywhere in the tool, which is strictly stronger than the env-carrying discipline #80 needed for bash.

**6. Field writes: fields resolved by name, values as Projects numbers.**
Project #43 and the six field names — Start date, Estimate days, Impl factor, Delivery factor, Review latency, Factor band — are constants in the tool; field and option IDs resolve at runtime by name, and a missing field or option is an advisory naming exactly what to create, never a failure. Numbers write as Projects number (float) values rounded to two decimals; the date writes as a Projects date. Ensuring item membership before writing mirrors the Start setter (add if absent, additive-only).

**7. Credential: `PROJECTS_PAT`, shared, consumed as `GH_TOKEN`.**
No new secret exists to provision — ADR-0019 already records this change as the second consumer of #80's credential, and the maintainer guide's Project-Writing Credential section already names it. The attribution and expiry trades come along: board writes show the PAT owner, and a rotated-away token degrades every run to the missing-credential advisory (visible per close and per sweep, never silent for long). The App upgrade path stays as ADR-0019 records it; both workflows' checkout means this change adds no new action beyond the unified pin, so a future token-minting step changes nothing structurally here.

**8. Advisory posture: every path exits green.**
Missing estimate, missing credential, missing fields, unresolvable boundaries, `not planned` closures — each is a `::warning` annotation and an exit 0. Annotations, not comments: the close and sweep surfaces are informational (the **Kit reminder** comment pattern is for merge advice; there is nothing to merge here). The checks are documented as never to be made required in branch protection.

**9. Board, Insights, and docs land as documented maintainer steps.**
Field creation (six fields, Public visibility, no Target date) and Insights configuration (average Impl factor grouped by the existing Closed field — no Iteration field to maintain — plus count per Factor band) are manual board-UI steps; Projects exposes no Insights API. The measurement document carries them as an operational checklist with the missing-step behavior stated (advisory failure, no values written). `docs/measurement.md` joins the committed nav's Maintainers section as "Enhancement Measurement"; the staging wrapper derives its own config from the committed nav, so the page reaches the strict build with no staging change. Five glossary entries land in `glossary/domain.md`; the divergence manifest gains one row for the workflows and tool (the agent-pin-gate row shape), and the Project-Writing Credential section names the measurement workflows as the credential's second consumer.

Dynamic view — one close-event run, every path exiting green:

```mermaid
sequenceDiagram
    participant EV as issue closed event
    participant WF as enhancement-factors.yml
    participant T as enhancement_factors.py
    participant API as GraphQL API
    participant CK as check run
    EV->>WF: closed (issue number, state_reason, body)
    WF->>WF: guard: PROJECTS_PAT present?
    alt secret missing
        WF->>CK: advisory annotation (green exit)
    else closed as not planned
        WF->>CK: no values, green exit
    else
        WF->>T: compute the issue (checkout @v7, python3)
        T->>T: parse **Estimate:** label from body
        alt no estimate label
            T->>CK: advisory, no values (green exit)
        else
            T->>API: board item + Start, backfilled from the earliest commit when empty
            T->>API: earliest merged apply-phase pull request
            T->>T: working days, factors (floor 0.25, cap 16), band
            T->>API: write five fields (item added if absent)
            T->>CK: green exit
        end
    end
```

## Risks / Trade-offs

- [PAT expires or is revoked; the automation degrades to advisory skips] -> every close and the weekly sweep surface the annotation, so the degrade is visible within a week; rotation steps live in the maintainer docs; the ADR-0019 App migration is the structural fix.
- [Board writes attribute to the PAT owner's account] -> accepted with the shared credential and recorded in the maintainer docs; the board's audit trail is documented as automation-written.
- [The estimate is gamed or drifts agent-aware] -> the rules pin authorship (maintainer, at filing, before agent involvement) and forbid revision; the automation parses what is written and the doc states the rubric is applied identically — the trend survives a systematically biased rubric, which is the stated semantics.
- [Push is not exactly branch cut — local commits precede the first push] -> the push's head-commit timestamp is the closest observable GitHub records; applied identically for every change, it stays a consistent yardstick, and the sweep backfill uses the same semantics.
- [UTC dates can shift a boundary day relative to the maintainer's timezone] -> consistency over precision again: every change is measured in the same frame, documented in the measurement doc.
- [Board field names drift or a field is deleted] -> fields resolve by name at runtime and a missing field draws an advisory naming it; the tool's constants are the single place to update.
- [The sweep re-advises estimate-less closed issues every week] -> accepted churn: bounded by board size, green, and informational; those issues predate the rubric or were filed without an estimate, and writing nothing is the specified behavior.
- [Multiple apply-PRs make earliest-opened the wrong boundary for summed human time] -> accepted for v1 with the rule stated; the first genuine multi-increment change can prompt a documented revision.
- [Rate limits under one shared PAT] -> event volume is small — issue closes, one weekly sweep, and cheap no-op runs on non-main pushes; concurrency groups prevent self-contention; revisited if it bites.

## Migration Plan

1. Land the tool, its tests, and both workflow files — inert by construction: without the secret every run advisory-skips green, and with the secret but no fields, runs advisory-name the missing fields.
2. Maintainer provisions the six board fields with Public visibility (measurement-doc checklist; UI steps primary, `gh project field-create` where it covers the field types), configures the two Insights charts, and confirms `PROJECTS_PAT` — already provisioned for #80, nothing new to create.
3. Land the docs in the same change: `docs/measurement.md`, the nav entry, the glossary entries, the divergence-manifest row, and the credential-section update.
4. Verify with the next change cut after landing: it records an estimate at filing, pushes its issue branch (Start appears), merges its apply PR, and closes (factors appear); this change's own issue #91 predates the rubric and advisory-skips — by design, the measurement starts with the next change.

Rollback: disable or delete the two workflows and delete the board fields; the automation is additive-only, so no other state needs cleanup.

## Open Questions

- Whether `gh project field-create` reliably covers Date, Number, and single-select creation on org projects — the doc's checklist carries UI steps as primary and CLI as optional; resolved during apply's documentation task, no design impact.
- Whether the GitHub App migration (ADR-0019's upgrade path) should ride this change or wait for org-owner availability — ADR-0019 records #91's work as the natural trigger, and this design consumes the credential in the App-migratable shape, so the migration remains a standalone follow-up.
- Whether multi-increment changes (several apply-PRs) need summed review latency — deferred until the first such change is measured.
- No in-force ADR needs supersession: ADR-0019 anticipated this change; ADR-0011 is honored by adopting the unified checkout pin in the compute workflow; ADR-0009/0010 are not triggered because no kit-owned path changes.
