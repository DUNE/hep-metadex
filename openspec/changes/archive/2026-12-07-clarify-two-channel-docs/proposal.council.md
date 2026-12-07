# Council Notes: proposal

## Author Summary

The author draft covered all four deliverables as seven bold-lead What Changes bullets (landing-page fix, canonical "versioned kit release" naming, dual-home content-routing rule, self-spec reconciliation, spec-index correction, follow-up issue, explicit out-of-scope), declared None/None capabilities with the `skip_specs` rationale, and organized Impact by surface. All quotations were re-verified against the tree rather than trusted from the issue's transcription; spec counts were avoided because the issue's "twelve" is already stale against the tree's thirteen.

## Reviewer Challenges

- The #70 claim contradicted itself (Why: "#70 is about to land the first genuine common capability"; What Changes: "the first is #70's immediate follow-up") and hard-coded an issue number into the README's launch sentence, violating the draft's own no-brittle-counts principle.
- "Retires the one-channel-two-names ambiguity … leaving 'template' to mean only the upstream template" overclaimed: the in-force `bootstrap-command` spec still says "template install" and stages as a reader-visible site page.
- The corrected spec-index definition knowingly collides with the `experiment-references` spec's "each common capability" wording, making the Capabilities rationale one-sided as drafted.
- The setup.md layout-table fix covered only the `openspec/specs/` row, while the adjacent `openspec/changes/` row commits the identical conflation and the scaffolding row implies all of `docs/` rides the kit channel.
- The governance.md rationale cited the Decision Rights row as coherent support while the row's parenthetical repeats the conflation being fixed elsewhere.
- The glossary file for the new self-spec term was unnamed; "not a spec delta" wording was imprecise; the follow-up issue's authoring convention was unstated.

## Resolutions

- Accepted: made the #70 statement single and factual (the workstream is in flight); the README reframe is order-agnostic, names no issue number or count, and the first common capability's landing change owns the sentence rewrite; added an "Ordering with #70" Impact bullet.
- Accepted: scoped the retirement claim to the prose this change touches, stated where "template install" survives (historical ADRs, capability specs), and named the staged spec page as a visible accepted residual in Impact.
- Accepted: the spec-index bullet now states the divergence from `experiment-references`' wording explicitly, and the follow-up issue owns that spec's phrasing.
- Accepted: extended the table fix to the `openspec/changes/` row and the scaffolding row's channel claim — the same table the deliverable names, the same "which channel carries what" question.
- Accepted: the `governance.md` Decision Rights parenthetical is recorded as a follow-up-issue residual rather than support for leaving the page untouched; the page itself stays unedited (planning decision honored).
- Accepted: self-spec lands in `glossary/technical.md` beside the spec-index entry it complements (design records the placement rationale); reworded the Modified Capabilities line ("would take a spec delta to fix, which the issue places out of scope"); the follow-up issue is filed with the intent-material template.
- Rejected: none — every reviewer challenge was incorporated.

## Remaining Risks

- The staged `bootstrap-command` spec page keeps teaching "template install" on the published site until the follow-up issue lands; the canonical-name deliverable is complete only in live prose (accepted residual, owned by the follow-up).
- If the self-spec placement question stays open past #70's landing, the corrected pages may need a second pass; the follow-up issue flags the timing, and design.md records it as an open question.
