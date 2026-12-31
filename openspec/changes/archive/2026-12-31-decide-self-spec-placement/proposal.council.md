# Council Notes: proposal

## Author Summary

The draft framed the change as its four issue deliverables: a placement decision (status quo confirmed, new ADR, no supersession, no mechanism change), two spec deltas (`bootstrap-command` carriage wording, `experiment-references` index framing), the `governance.md` row generalization, and the intros' store-purpose qualifier — with Modified Capabilities naming only the verified stale requirements and a "keeps standing" boundary for the rest. It honored both maintainer decisions from the grill-me interview and left exact wording, ADR structure, and review-trigger questions to later stages.

## Reviewer Challenges

- The Why section ran three sentences against the template's 1–2 sentence rule, with the timing argument separable from the problem statement.
- ADR citations (ADR-0003's gate, ADR-0012's command ownership, ADR-0014's in-site roots) and the glossary terms "Reference content"/"In-site root" were asserted without the reviewer seeing verification; "Reference content" was suspected invented.
- The restated *Kit-shipped command* requirement adding "checksum-verified" and the restated *Spec index injection* preserving "the exact command to fetch it" looked like normative additions contradicting the "restate only / no breaking changes" claim.
- "Supersedes no in-force ADR" rested on an unverified reading of ADR-0001 — if ADR-0001's channel-1 wording were common-capability-only, confirming self-specs on channel 1 would be a revisit requiring a superseding ADR.
- Glossary bolding was internally inconsistent (plural forms, case shifts, unbolded "self-specs" beside bolded ones) and several bolded strings were unconfirmed as glossary terms.
- The placement bullet embedded ~200 words of five-argument ADR rationale — design/ADR content in the proposal.
- "Reader effects" overclaimed: a spec-text edit does not change what experiment maintainers "read" in the machine-generated index.
- The Kit discipline bullet enumerated `glossary/**` among touched files, contradicting the "no glossary edits" bullet.
- No merge-coordination note for #70, which edits the same README/index intro region.
- The scenario retitle (*A template install carries the command*) was not named in the left-open list despite being delta-visible.
- Whether adding an ADR to `adr/` requires a companion edit (an index page) was unexamined, leaving Files changed possibly incomplete.

## Resolutions

- Accepted: Why compressed to two sentences with the "why now" clause retained (the template's own question); the placement bullet now carries the decision, headline rationale, the ADR's binding statement, and the no-mechanism-change consequence, leaving the full argument to the ADR; "checksum-verified" dropped from the *Kit-shipped command* restatement (checksums are the *Versioned kit install* requirement's normative business — the restatement is carriage-only); the ADR-0001 basis made explicit; reader effects rephrased (the specs and pages now describe the index as it actually arrives — the machine-generated index is unchanged); Kit discipline rephrased to "none of the touched paths are kit-owned" with the touched set enumerated and glossary dropped; a #70 merge-conflict clause added; the scenario retitle named in the left-open list; "Kit release" and "Kit release gate" bolded as the glossary terms they are.
- Rejected: the unverified-claims objection — every challenged citation was verified by direct read before finalizing: ADR-0003 (the `valid: true` validation gate), ADR-0012 (titled "Ship kit commands as kit-owned files fetched from kit releases"), ADR-0014 (the four staged reference roots include `openspec/specs/`), ADR-0001 (its channel-1 operative wording is the generic "spec index"), and "Reference content"/"In-site root" are glossary terms in `glossary/technical.md`. The "exact command to fetch it" objection — that phrase is preserved verbatim from the current *Spec index injection* requirement and matches the upstream Stores documentation's own injection wording; it is not an addition. The unbold-plurals policy — house practice in the two most recent archived proposals bolds glossary terms at every prose occurrence with case and plural following the sentence; adopted as one policy and applied consistently, with "OpenSpec Stores" (the upstream feature name) unbolded per #72's precedent.
- Deferred: the ADR's review trigger (index-noise reports, upstream filtering support) — adr stage; exact normative wording of both MODIFIED requirements and the retitled scenario — specs stage; intro-qualifier and governance-row phrasing, and whether edited pages cite the new ADR — implementation.
- Post-council maintainer decision (specs stage): the pinned CLI 1.16.0 forbids a MODIFIED requirement from dropping or retitling a scenario, forbids REMOVED+ADDED under the same requirement name, and applies the omission check across RENAMED — all verified empirically. The maintainer chose the one green vehicle for the scenario retitle: REMOVED *Kit-shipped command* + ADDED *Kit command carriage* (mechanism-neutral name), and the proposal's delta-shape bullets were synced to that decision.

## Remaining Risks

- The upstream unfiltered-injection claim is load-bearing for the ADR's rationale; it was re-verified against the live Stores documentation for this change, but the Stores feature is beta — the ADR's review trigger (if adopted) is the standing hedge.
- No ADR index page exists to update (verified: docs cite individual ADRs; the site's Reference navigation is staging-derived), so Files changed is complete — but the new ADR joins the strict-gated staged corpus, so its own links must be clean.
- The scenario retitle is structurally ordinary for a MODIFIED requirement, but `openspec validate` semantics over renamed scenarios get a first-class check at the specs stage.
