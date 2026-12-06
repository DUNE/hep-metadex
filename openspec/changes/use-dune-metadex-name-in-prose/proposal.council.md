# Council Notes: proposal

## Author Summary

The proposal frames the change as the ADR-0017 brand-versus-identifier policy applied to a referenced project: of 28 slug-matching lines across 10 files, 12 rename (11 markdown prose/link-text lines plus one spec requirement body, 13 occurrences) and 16 keep (2 PR-link URLs, 14 scenario identity steps). It carries one delta spec (`adopter-onboarding`'s *Quick start from a fresh repository* requirement body), renders the glossary example list mixed (DUNE Metadex renames; eic-metadex and sphenix-metadex keep slugs), records no new ADR (the change's ADR review notes ADR-0017's reach), claims no kit activity (no kit-owned file mentions the adopter), and holds the boundary — this repository's references only, archive and site output untouched. The three delegated decisions were settled with the user before drafting (scenario steps keep; glossary renames dune-metadex only; no new ADR).

## Reviewer Challenges

- The first What Changes bullet claimed "12 lines, 13 occurrences" while listing only the 11 non-spec rename lines — the same defect class the #61 precedent's council caught.
- Impact's "eight files take renames" conflated apply-time edits with the archive-time delta sync that rewrites the main spec — a deviation from the #61 precedent's explicit apply/archive split.
- The ADR-content sentence said Status/Date/options/outcome/consequences "stay untouched" while also saying the ADRs "change only brand rendering" — self-contradictory where renamed lines sit inside those sections.
- Quoted phrases (the requirement body, the When-steps, the store-identity steps) and citations (the archived change's name and three-tier adjudication, v1.2.2, ADR-0014, the ADR-0009 attribution for the kit-release-gate clause) were asserted without in-draft verification.
- The Why never named the receiving actor; "all twelve lines are Given/When/Then identity steps" missed the And-step; the keep bullet had no occurrence count; "No breaking changes" duplicated "Touch markdown only"; the spec-index claim rested on an unverified assumption about index generation; the kit-ownership claim for markdown files cited the non-markdown fact.

## Resolutions

- Accepted: the rename bullet now states 11 lines / 12 occurrences for the markdown set and counts the spec requirement body separately (12 lines / 13 occurrences total); the closing sentence states the full arithmetic (12 + 16 = 28 across 10 files, 8 edited).
- Accepted: Impact splits timing — seven files at apply time plus the change's new delta spec; the main `adopter-onboarding` spec changes only at archive via sync, the #61 timing.
- Accepted: the ADR bullet adopts the issue's own phrasing — sections "unchanged apart from the brand rendering" — after verifying the placements: `adr/0001`'s Follow-up sits in Consequences, `adr/0005`'s lines in Context and Decision Outcome.
- Accepted with verification: every quoted phrase was checked against the working tree and is exact (`adopter-onboarding` requirement body and both When-steps; `store-identity` checkout/directory/working-tree steps); the archived change name `2026-12-06-use-hep-metadex-name-in-prose`, its three-tier adjudication (design D1), the v1.2.2 release, and ADR-0014's reference-content staging are all verified against the repository. Quotes stay exact, not paraphrased — they anchor the delta.
- Accepted: ADR-0009 now cites only "no kit release"; the kit-release-gate clause stands without it (the gate is ADR-0010's archive-time discipline and simply does not apply).
- Accepted: the Why names the readers (HSF evaluators, adopter maintainers, prospective adopters); the no-delta clause reads Given/When/Then/And; the keep bullet states 16 occurrences; "No breaking changes" merged into a closing sentence with the arithmetic.
- Rejected: the spec-index claim is dropped — the index's generation contract does not guarantee the assumption, and no issue rule requires the claim.
- Rejected: downgrading quotes to paraphrase — verified-exact quotes carry the proposal/specs contract.

## Remaining Risks

- The counts derive from the 2026-12-06 working-tree survey; a line moved before apply shifts a count by one — the tasks stage must re-derive counts from the working tree rather than trust this table.
- The main spec's requirement body edits only at archive (sync); a contributor editing `openspec/specs/adopter-onboarding/spec.md` during apply would break the delta mechanism — the design and tasks must carry the timing rule.
- The scenario-step keep rationale ("the visitor checks the repository at its slug") must ride into the delta spec's own wording so a later reviewer does not re-litigate the asymmetry between a renamed requirement body and kept scenario steps.
