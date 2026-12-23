# Council Notes: proposal.md

## Author Summary
The adversarial-author drafted the proposal from issue #91's intent material plus the settled grill-me decisions: three working-day metrics (impl factor, delivery factor, review latency) against a maintainer-recorded unassisted baseline estimate; a new `enhancement-factor-measurement` capability plus a `docs-site` navigation delta; six Public-visibility board fields on project #43; deterministic push/close/sweep automation on a stdlib Python tool with tests; `PROJECTS_PAT` shared per ADR-0019; divergence-manifest rows with no kit-owned file changes and no kit release. The author flagged the kit-reminder "no checkout" phrasing as inapplicable to the compute workflow (which checks out to run the tool) and excluded tunable minors (cap threshold, holiday handling, floors, tiebreaks) to design.md.

## Reviewer Challenges
- Internal contradiction on who records the estimate: "the maintainer records" (What Changes) vs "issue filers record" (Impact → People) — the second licenses a non-maintainer to set the yardstick.
- Sweep scope understated: the draft attached the weekly sweep only to metric fields, dropping the Start backfill the settled decisions require.
- "Five unassisted phases in quarter-day steps, with session-counting and reference-class crutches" suspected fabricated (not in the reviewer's condensed requirements) and over-committed to HOW.
- The #82 citation (board surfacing from the docs site) suspected invented.
- Out-of-scope fencing dropped: hands-on-time measurement, agent-generated/revised estimates, planning-accuracy metrics, and cross-repo aggregation appear nowhere, inviting specs-phase creep.
- The glossary deliverable had no home in the capability contract, so it could silently vanish from the specs phase.
- "Consistency, not accuracy" — the load-bearing WHY — was missing.
- Start phrasing inconsistency: "set once at branch cut" vs "sets Start on first push" (the push is the observable event; cut is not).
- Test execution unaddressed: the suite was added with no statement of where it runs.
- Open questions flagged: "per-iteration medians" without an Iteration field; which factor the Insights "average factor" charts; whether the sweep backfills historical issues closed before the capability exists.

## Resolutions
- Accepted: maintainer records the estimate in both places (whoever files, the yardstick is the maintainer's, added before work starts).
- Accepted: the sweep now "backfills a missing Start" alongside writing the metric fields.
- Accepted: out-of-scope fence sentence added after the What Changes list, naming all four exclusions plus the lifecycle-gates boundary.
- Accepted: the new capability's description now covers the glossary entries and interpretation guidance.
- Accepted: "consistency, not accuracy, is the requirement" restored to the Why section.
- Accepted: Start phrasing unified as "set by the first push to the change's issue branch, once, never updated afterward."
- Accepted: the test suite is stated to run through the maintainer toolchain like the existing gate suites (validate.yml runs only `openspec validate`; no Python tests run in CI today, and inventing a CI test run would be scope creep).
- Rejected: removing the rubric detail — verified verbatim in issue #91 (the Deliverables name "the unassisted-baseline estimation rubric with its session-counting and reference-class crutches"); it is deliverable-level content, not invention. Kept, compressed.
- Rejected: removing the #82 citation — verified verbatim in issue #91's References ("#82 — board surfacing from the docs site (field visibility interacts)"). Kept.
- Deferred to design.md: the definition of "iteration" under Closed-field grouping; which factors the Insights average charts; historical-backfill semantics for issues closed before the capability exists (no estimate or Start → advisory skip, no values); the tunable minors (16x cap, Mon–Fri/no-holiday working days, 0.25-day floor, first-opened apply-PR tiebreak).

## Remaining Risks
- The board's Projects-v2 field-write surface (field IDs, number formatting, date fields) is verified only through #80's investigation; the apply phase may discover API details that bend the design's workflow shape.
- Public visibility of per-issue factors exposes performance numbers for every change; the maintainer accepted this in the grill-me round, but the first few measured issues may prompt a revisit.
- The push-triggered Start setter cannot filter branch names by pattern in the workflow trigger, so it will run on pushes that match nothing and must no-op cheaply; the design must keep that run quiet and green.
