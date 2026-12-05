# Council Notes: proposal.md

## Author Summary

- Drafted per the #24 precedent (dense single-paragraph Why ending on the kit-replication argument; deliverable bullets closing with out-of-scope; Affected files / Process / Downstream impact lines), plus a Kit-release impact bullet since #24 predates the release machinery.
- Verified all project facts against the tree before drafting: the skill's core rule/Red Flags wording, the `change-branching` spec's seven requirements, the stale two-gate record in `docs/maintainer.md`, `KIT-MANIFEST.yaml` ownership classes, `.metadex-kit` 1.1.0, CHANGELOG conventions, existing glossary rows, and the "Merge the implementation PR" wording lineage (#22 → #47 → #48, PR #56).

## Reviewer Challenges

- The gate's spec-delta home was structurally wrong: grafting new gate behavior into the "Phase sequence and merge discipline preserved" SHALL-NOT-alter requirement contradicts its purpose, and "Change work reaches main only by pull-request merge" was accounted nowhere — the schema's own instruction says new concerns use ADDED.
- The divergence record undercounted the fork: "all three gates" misses the consent-rule/Red-Flag sharpening and the task-list authoring alignment, both silently reverted by a naive sync — a recovery following that record would recreate the #56 ambiguity. Precision: "the two amended gates" literally appears in the drift-impact entry and the spec requirement, while the manifest row names the two gates.
- The task-list authoring alignment had no spec-level home — a named deliverable and observable behavior the Modified Capabilities contract never assigned, so the specs stage would have received no instruction to spec it.
- The Why briefly implied the skill lacks an authorization rule ("gates govern when, not who authorizes") — the core rule governs who; the gap is what counts as the ask.
- The "Unaffected at spec level" bullet was a non-capability item inside the delta-contract section.
- "MINOR per the versioning contract" overclaimed — the rubric says MINOR = new kit *components*; a gate in an existing skill is behavior, not a component.
- The Impact did not state that this change's own `tasks.md` dogfoods the open-and-gate phrasing.
- Risk: the `AGENTS.md` divergence-manifest row records only the intent-prompt pointer — adding the merge-gate line unrecorded repeats the drift blind spot (and the issue-branch bullet is already unrecorded).
- Risk: gate edge semantics (an unprompted explicit merge command; red checks) were delegated to design without being named.
- Risk: adopters inherit a materially stricter hard stop shipped as a MINOR — the CHANGELOG entry should say so plainly.

## Resolutions

- Accepted: rebuilt the Modified Capabilities contract per-requirement (the #48 precedent) — ADDED *Human review gate* carrying the present-and-wait norm plus its surfaces (the task-list authoring alignment and the `AGENTS.md` pointer as observable behavior); MODIFIED *No-auto-git rule intact* (consent sharpened for merges), *Phase sequence and merge discipline preserved* (premise updated to the three-gate amendment; sequence, apply gate, archive gate preserved), and *Fork recorded and recoverable in maintainer guidance* (full amendment surface); UNCHANGED the other four requirements, including *Change work reaches main only by pull-request merge* — the gate changes who authorizes the merge, not where work lands.
- Accepted: the divergence-record deliverable now covers the full amendment surface (three gates, the consent/Red-Flag pin, the task-list authoring alignment), worded against each surface's actual text.
- Accepted: the task-list authoring alignment lives in the ADDED requirement as spec-level observable behavior.
- Accepted: reworded the Why gap as "what counts as the ask", folded the unaffected-capabilities note into the `change-branching` bullet's trailing prose, justified the bump as the settled decision and nearest-fit reading, and added both dogfood notes (this change's `tasks.md` uses the open-and-gate phrasing; its own PR is first through the gate).
- Accepted (assumption recorded): extended the settled manifest-and-AGENTS.md grill decision by one phrase — the `AGENTS.md` divergence-manifest row records its pointer lines (the pre-existing unrecorded issue-branch bullet and the new merge-gate bullet), keeping the record sync-recoverable; treated as a minor record-accuracy extension rather than re-grilled.
- Accepted: named the design-stage questions (gate wording/placement; unprompted explicit merge command; red checks) in a "Decisions deliberately left open" paragraph, and required the CHANGELOG entry to state the stricter adopter behavior plainly.
- Rejected: none — every challenge was incorporated or recorded.

## Remaining Risks

- The gate is process discipline, not mechanical prevention (ADR-0010's lesson): an agent session that never loads the skill can still merge — the `AGENTS.md` pointer narrows but does not close that seam, and GitHub-side enforcement stays out of scope by the issue's ruling.
- Adopter agents inherit a hard stop before implementation merges; adopters wanting autonomous merges must record an intentional divergence from the kit-owned skill.
- The pre-existing `AGENTS.md` manifest-row undercount is fixed in passing; no other manifest row is audited by this change.
