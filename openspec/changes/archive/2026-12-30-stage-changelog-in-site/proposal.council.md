# Council Notes: proposal

## Author Summary
- The author drafted the proposal on the #83 (stage-contributing-in-site) precedent: a dense Why naming the bounce and the parked-decision/ADR-0018 provenance; What Changes bullets for the second single-file root, the flat Reference entry, the tier flip, the changelog's own link resolution, the spec delta, glossary rows, red-first tests, and the config header comment; a "decisions deliberately left open" paragraph; `docs-site` as the sole modified capability with an Unchanged-requirements enumeration; and the #83-style Impact set.
- The author deliberately did not decide the three delegated items (flat-entry table structure, glossary amend-or-stand resolution, built-HTML spot-check extension) and flagged the ADDED requirement's name as specs-stage-finalized.

## Reviewer Challenges
- "No breaking changes" contradicted What Changes: the generated nav gains an entry and the staged tree grows, so "every staged source stay untouched" read false.
- Out of scope cited a requirement name — "Contributing section before Reference" — that does not exist as a requirement in the live spec.
- The Capabilities summary asserted the GitHub tier's enumeration "drops CHANGELOG" without verification against the live requirement text.
- "Settled in this change's planning" attributed the placement settle to the wrong place and read as process narration.
- The **in-site root** glossary-row candidate extends beyond the issue's delegated **reference content** row.
- Redundancy between the What Changes bullets and the left-open paragraph; a ~140-word run-on opening Why; the strict-build rule absent from What Changes; the nav-coupling bullet stated only one of two failure modes; the H1 title rule and the titles-in-configuration rule sat unreconciled; the gate-growth trade-off overstated what future changelog entries add; the positional anchor ("between Specifications and Change Archive") is exact only against the current section list.

## Resolutions
- Accepted: rewrote "No breaking changes" to name exactly what changes (the generated navigation gains the changelog entry; the committed nav file and docs sources stay untouched). Attributed the Contributing placement to the live *Site landing page and full navigation* requirement. Verified the live *Out-of-tree link resolution* text and corrected the delta claim: its GitHub tier never names CHANGELOG among its remaining targets — the link resolves by the residual clause today — so the delta only widens the in-site tier's single-file enumeration and the GitHub tier stands as written. Re-attributed the settle to issue #116's explore-mode planning. Kept the **in-site root** companion candidate but marked it proposal-added beyond the delegation, for the design stage to fold in or drop. Deduplicated the left-open paragraph, split Why into three sentences, added the strict-build clause to the staging bullet, stated both nav failure modes (missing section title, or an unwanted top-level section), reconciled the title rule (H1-derived at build time, carried in the derived configuration, never front-matter), and softened the gate-growth trade-off to headings and anchors joining the validated corpus.
- Rejected: softening "mirroring the #83 precedent" and the maintainer-toolchain statement — both verified directly (the #83 tasks' header-comment step and the current `zensical.toml` header; the project's stated stack).
- Deferred: the binding positional-anchor phrasing — the issue's "between the Specifications and Change Archive subsections" stands, and the specs stage fixes the normative wording should the section list ever change.
- Primary-agent correction beyond the review: the corpus count — CHANGELOG.md carries **six** reference-style release-tag definitions, not seven (recount of lines 62–67), and the `## [1.2.3]` heading has no matching definition, so it renders as plain text today; the final text states both.

## Remaining Risks
- The changelog's `## [1.2.3]` heading has no reference-style definition; apply-time spot checks must not mistake its plain-text rendering for a regression, and CHANGELOG.md content is out of scope for this change.
- Zensical's rendering of a mixed nav list (subsections plus one direct page entry) is unverified until the apply-time spot checks run; the design stage owns whether those checks extend to it.
