# Council Notes: proposal

## Author Summary
The adversarial-author draft built the proposal around the reader-experience problem (the landing page's Contributing bullet bouncing to GitHub), the single-file staged root as a fifth **in-site root** at `reference/CONTRIBUTING.md`, the generated Contributing navigation section before Reference, the two-tier flip of the landing-page link with no docs-source edit, the first real-corpus exercise of the staged-page rewrite, the three-part spec delta (two MODIFIED requirements plus one ADDED), the ADR-0014 ruling as an explicit adr-stage deliverable, the new glossary term, and test coverage. The reviewer verified the draft's checkable claims against `tools/docs_site.py`, `CONTRIBUTING.md`, `docs/index.md`, `zensical.toml`, the live docs-site spec, `KIT-MANIFEST.yaml`, ADR-0014, and the 2026-12-04 precedent, and confirmed all six issue Rules and all three Deliverables have a home, the adr stage is not pre-decided, and the settled planning decisions are honored.

## Reviewer Challenges
- The Why's "the one part of that guide still bouncing readers away" overclaims: `docs/index.md` also links the README through the GitHub tier, and the draft's own Known trade-offs says README/LICENSE/CHANGELOG keep their bounce — Why and Impact disagreed on a checkable fact.
- The out-of-scope paragraph lacked the precedent's declared-deliverables carve-out: the change writes a new `glossary/technical.md` row (a staged root) and possibly a new `adr/` file, which an unqualified "no source under the roots is edited" would contradict.
- The Modified navigation bullet under-specified the delta's noun widening: the live requirement scopes full coverage to "every staged **reference content** page," and CONTRIBUTING.md is not reference content, so the delta must widen the coverage noun or the Contributing entry strands outside every coverage requirement.
- The ADDED requirement's "no kit-owned path joins the staged set" restated a clause of the Unchanged *Reference-content staging* requirement — double-owning one norm.
- The Why's final clause duplicated resolver mechanics that bullet 4 owns.
- Unhandled risk: the landing page's "see CONTRIBUTING.md in the repository" wording outlives the tier flip — a residual misdirection the no-docs-source-edit rule cannot fix in this change.
- The proposal's "`_staged_page_path` already yields it" could mislead later artifacts into underestimating that only that one helper is ready: the staged-roots table needs exact-match handling for a single-file entry, and the nav derivation only appends today.

## Resolutions
- Accepted: qualified the Why's claim — the contribution policy is "the piece of that guide this change can pull in-site with no docs-source edit," with the README and license bounces named as the deliberately GitHub-tier set; the Readers bullet was simplified to match.
- Accepted: added the declared-deliverables carve-out to the out-of-scope paragraph (the glossary row, the adr stage's ruling, and the change's own artifacts are the only writes into the staged roots).
- Accepted: the Modified navigation bullet now states the full-coverage noun widens from staged reference-content pages to every staged page; the Spec delta bullet records it too.
- Accepted: dropped the kit clause from the ADDED requirement bullet — kit-untouched lives in Impact (Workflow scaffolding) and out-of-scope, and the Unchanged *Reference-content staging* requirement keeps owning the four-roots kit norm.
- Accepted: trimmed the Why's final clause; bullet 4 owns the resolver facts.
- Accepted: added the stale-wording residual to Known trade-offs, routed to future content work per the issue's rules.
- Accepted: softened the staged-path bullet and named the two concrete design-stage mechanics (exact-match handling; before-Reference insertion) in the decisions-left-open paragraph.
- Rejected: none — every challenge was incorporated or already covered.
- Deferred: the exact ADDED requirement name and delta wording (specs stage); the resolver's matching mechanics and nav-insertion shape (design stage); ADR-0014's treatment (adr stage).

## Remaining Risks
- The strict gate will validate a staged copy of a file this change cannot edit; remedies stay staging-side per the precedent's D6 charter, and a future CONTRIBUTING.md edit that breaks a link or anchor still trips CI until a staging-side remedy lands.
- The regex generalization widens what the rewriter sees on every page; the behavior-preserving pass-through must become a test-covered invariant at apply, not an assumption.
- The residual "in the repository" wording on the landing page misdirects slightly after the flip; acceptable per the issue's no-docs-source-edit rule and flagged for future content work.
