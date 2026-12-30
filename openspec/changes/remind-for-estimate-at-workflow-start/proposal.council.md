# Council Notes: proposal.md

## Author Summary
The author draft framed the Why around the estimate's invisibility until unrecoverable (the close-time advisory skip), the verified failure record, and the branch-cut deadline; proposed the two deliverables (context-block addition, filer-checklist note) with the five binding rules plus the two maintainer-interview resolutions stated as binding; listed the design-open decisions; and routed the delta to `enhancement-factor-measurement` as a single additive requirement, with Impact split repo-local vs kit-shipped concluding no Kit release.

## Reviewer Challenges
- [High] Why's branch-cut claim ("Start … happens inside the propose phase") was mis-sourced to the measurement doc's table and contradicted the accepted residual — a new+continue flow that never runs propose still reaches a branch cut, so the cut cannot live only inside propose.
- [High] The skills exclusion was misattributed to #91's estimate-carrier decision — the existing requirement pins only the issue form and the intent-prompt guidelines; skills are excluded by #113's own scope and the manifest's kit ownership.
- [Medium] "The first three measured-lifecycle closes (#91, #110)" contradicted its own arithmetic and the verified record (exactly two closes before the worry; #54 predates the automation; #99 closed later, estimated by hand).
- [Medium] Saying the filer-checklist note "extends the measurement-document requirement" invited a wrong MODIFIED delta at specs time, contradicting the draft's own "purely additive" claim.
- Parser internals ("first match wins; out-of-bounds and off-quarter-step values included") leaked tool implementation detail into a Why document.
- "Add the label on their answer" left the degraded path (issue body cannot be edited) unstated, and whose number the label carries was implicit.
- "Surfacing invites revision" appeared three times, nearly verbatim.
- The multi-issue design question's wording implied a possible multi-issue mandate beyond the singular binding rule.
- The context block's "reaches the artifact workflows" was asserted without showing how each workflow consumes it.

## Resolutions
- Accepted: re-sourced the branch-cut claim — Start is the first push of the **issue branch** (measurement doc's table); the cut is ask-first before the change's first commit (change-branching spec), arriving at the propose-start gate or, in a new-then-continue flow, the gate before that flow's first commit — which keeps the accepted residual coherent.
- Accepted: split the attribution — form and guidelines pinned by the existing requirement; skills excluded by this change's scope (verified against `openspec/specs/enhancement-factor-measurement/spec.md` and `KIT-MANIFEST.yaml`).
- Accepted: corrected the closes record to the verified facts (primary agent confirmed via issue bodies and the enhancement-factors workflow run history: #91 and #110 are the only pre-worry measured-lifecycle closes; both lack labels; #54 predates the automation; #99 carries 2.5 days added at propose start).
- Accepted: the filer-checklist note is now a rule of the new requirement, leaving the measurement-document requirement unmodified — the delta stays one ADDED requirement.
- Accepted: trimmed the parser internals to the doc-level statement ("anything that does not parse as the pinned format is a missing estimate").
- Accepted: "records the maintainer's number in the pinned label on their behalf" plus the degraded-path rule (say so and proceed — never block).
- Accepted: "surfacing invites revision" now appears once, in the Capabilities preview.
- Accepted: multi-issue reworded as a degenerate case design pins "without widening it."
- Accepted: the context-block reach is now stated per workflow (propose loads it at its context step; new and continue receive it in the per-artifact instructions payload — verified against the command files), with the exact firing point moved to the design-open list.
- Post-review: the delta spec pins the parse notion (a label that does not parse as the pinned format is a missing estimate — the automation's own notion) and the named-or-linked issue test (the grill-me resolution), so the proposal's design-open list was narrowed to wording-level residue; artifacts stay coherent.
- Rejected: none — every challenge was either accepted or already verified by the primary agent.

## Remaining Risks
- The reminder is prompt-level guidance riding a context block, not machinery — its reliability is the agent's compliance, the same class as the existing subagent-routing discipline; accepted as the established repo pattern.
- In `/opsx-new` the context block arrives via the instructions payload (step 5), later than a literal "workflow start" — still before any branch cut or artifact work, but design must word the firing point to match the actual arrival.
- The no-issue new+continue residual (an unreminded branch cut) is accepted, not closed.
