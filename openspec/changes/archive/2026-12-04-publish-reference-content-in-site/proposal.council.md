# Council Notes: proposal

## Author Summary
The author drafted the proposal around the issue's thesis: 86% of out-of-tree link traffic (93 of 108 links) targets content that could be site pages, ADR-0007 explicitly deferred this follow-up, both preconditions now hold (#47's sectioned navigation landed; the 2026-11-19 spike verified the staging pipeline and strict build), so the glossary, ADRs, specs, and change archives become in-site reference content. New capabilities judged none — the `docs-site` capability absorbs the delta (two modified requirements, one added staging requirement, seven unchanged). The four delegated decisions (archive depth, URL layout, Gherkin highlighting, staged-page links to GitHub-only roots) kept open; the two grill-round decisions (successor ADR-0014, two new glossary terms landing at implementation) carried in; no breaking changes.

## Reviewer Challenges
- Stale spec count: draft said "ten capability specs" (Why and Impact) while the verified tree holds eleven.
- "This change's only writes into those trees are the new ADR-0014 file and the two glossary rows" was false as written — the change's own artifacts under `openspec/` are also writes.
- "The only reader-visible change is the link rewrite" contradicted the Reference-navigation deliverable — navigation renders on every page.
- "Titles-in-configuration invariant extends to the staged pages" foreclosed the delegated committed-vs-derived nav mechanics.
- The ADDED requirement's "copies the four roots" read as full-depth staging and tensioned the delegated archive-depth decision.
- Kit-path claims overbroad and falsified today: `docs/intent-prompt-guidelines.md` is kit-owned AND already staged as part of `docs/`, so "kit-owned paths are never staged" was false read absolutely.
- Known trade-offs omitted the sharpest risk: the strict gate validates staged copies of sources the change is forbidden to edit — no source-side remedy exists for a future failing link or anchor.
- "93 of 108 targets the four roots" misreadable — all 93 target `glossary/` and `adr/` only.
- Numbering drift: exact "93 of 108" in Why vs "~93" later.
- "Sources are copied verbatim" ambiguous between sources-untouched and staged-copies-byte-identical (the latter would constrain the delegated URL layout).
- "No existing docs page is edited" misattributed to the issue (the issue requires links stay relative; the broader stance is the change's own).
- "ADR-0007 deferred exactly this follow-up" overreached (the quote covers glossary/ADR inclusion only); "successor precedent set by ADR-0013" stated as unverified.
- Staged-filename collision risk unnamed: eleven archived changes carry identically named `proposal.md`/`design.md`/`tasks.md`/`adr.md` files.
- The ADDED requirement needed explicit justification against the issue's stated delta scope (link resolution and navigation coverage).
- Reviewer also flagged possibly-unverified specifics (#47/PR #53, the ADR-0007 quote, #22's note, `glossary/domain.md`) and that the UNCHANGED assertions are predictions, and that "seven existing pages keep their URLs" is a new invariant the issue does not state.

## Resolutions
- Accepted: spec count corrected to eleven (with an as-of note for the issue's older counts); the out-of-scope enumeration scoped to *existing* sources with the change's own deliverables named as the only writes; the no-breaking-changes statement now names exactly two reader-visible changes (link rewrite + Reference section); the nav invariant restated mechanics-neutrally (titled entries, full coverage — where titles live stays delegated); the ADDED requirement made depth-neutral ("at the archive depth the design decides"); kit-path claims scoped to *source modification* and *newly staged paths*, with `docs/intent-prompt-guidelines.md`'s existing treatment stated; the strict-gate-vs-no-edit collision named in Known trade-offs with the remedy explicitly handed to design; the Why sentence reworded to "93 point into `glossary/` and `adr/` alone"; exact counts used everywhere with as-of framing; "verbatim" replaced by sources-never-moved-renamed-edited plus staged-copy handling delegated; the docs no-edit stance attributed to the issue's link rule plus this change's own scoping; "deferred the glossary/ADR core" softening; the filename-collision input added to the delegated URL-layout decision; the ADDED requirement justified as a normative home for the issue's own staging rules.
- Rejected: treating #47/PR #53, the ADR-0007 quote, #22's out-of-scope note, and `glossary/domain.md` as unverified — the primary agent verified each directly during exploration (issue state via `gh`, ADR-0007's line 34 text, the archived proposal's out-of-scope bullet, the glossary file read) before the authoring round, so no artifact change was needed; "ADR-0013 precedent unverified" — ADR-0013 exists as a successor ADR extending the docs-site story without amending ADR-0007 (file and title verified), so the precedent stands with precise wording.
- Deferred: the committed-vs-derived nav mechanics, archive depth, URL layout (including collision namespacing), Gherkin-fence highlighting, staged-page link handling, and the staging-side remedy for uneditable-source link failures → design stage; carrying the "seven existing pages keep their URLs" invariant deliberately into design and ADR-0014 → design/ADR stages.

## Remaining Risks
- The strict gate over uneditable sources is an ongoing failure class: anchor-slug drift between GitHub-style and Zensical-generated slugs on `#anchor` fragments will keep testing CI with no source-side remedy until the design picks one (per-link granularity, staged-copy patching, or gate scoping).
- Counts in the proposal are as-of-today snapshots (108 links, 13 ADRs, 11 specs, 11 archives); they will drift again before implementation.
- Navigation mechanics for roughly a hundred staged pages are unresolved until design; both committed-config and derived-config routes have maintenance costs.
- The four delegated decisions and the grill-round decisions (successor ADR-0014, glossary rows at implementation) constrain but do not yet specify the design — the design stage owns their resolution.
