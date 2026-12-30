# Council Notes: proposal.md

## Author Summary

One author round (`adversarial-author`); the draft traveled in the author's reply because its file write did not land, and the primary agent wrote it verbatim before review. The draft carried the four template sections, the single-capability contract (`mermaid-lint-gate` new; no modified capabilities), all four issue deliverables plus the standing-convention glossary row, the no-kit-release expectation, and one dense open-decisions paragraph covering the six issue-delegated decisions with pattern-derived narrowing constraints. Author's deliberate choices: one capability following #68's bundling precedent; the archive-normalization requirement phrased conditionally on the open gate-scope decision; the flagged-text-only normalization constraint stated unconditionally so it binds either branch.

## Reviewer Challenges

- The "no breaking changes" paragraph flatly denied an outcome the open scope decision can produce — under whole-corpus scope the change does modify eight archived diagrams.
- "Pasteable fix" was promised for all three hazard classes but specified for one; the obvious remedy candidate is a trap — entity forms end in `;` and would trip the very separator the semicolon class flags.
- Three spec-contract concepts were unbounded (the #68 council lesson): "`sequenceDiagram` statement text" (which line types?), "classifies each block" (no taxonomy, no behavior for unclassifiable blocks), and the bare-`#` region bound (edge labels, subgraph titles, other kinds left to be discovered at scenario time).
- The tool's invocation surface was missing, though the changed-files branch and the design-stage authoring rule both presuppose file-scoped operation.
- The capability contract bundled no outcome semantics — how findings and severities map to exit status and the check's visible result — leaving the gate's core scenario unwritable.
- The mutable count "8" was baked into the spec contract as a requirement constituent.
- The before-merge claim ignored that blocking force rides branch-protection settings outside the tree (#68's final text deliberately claimed less).
- Adjacent mentions of the test suite (Maintainer toolchain) and the CI step (preinstalled python3) invited conflation; "matching the zero-runtime Maintainer toolchain" mis-cited the term.
- "A kit maintainer" overreached the issue's actor — nothing here is kit-specific.
- The standing-convention attribution narrowed a multi-precedent convention to #68 alone.
- The design-stage rule's spec branch was thin: only the rule's presence and wording in `openspec/config.yaml` is testable; the authoring-time effect is prompt-level guidance, not machinery.

## Resolutions

- Accepted: "no breaking changes" restated — the lint never writes; the only permitted edits to existing diagrams are the flagged-text-only archive normalization, only under whole-corpus scope; the changed-files branch leaves the archive untouched.
- Accepted: the bare-`#` remedy stays named (`#35;`); the semicolon and `<tag>` remedy texts added to the open-decisions list with the trailing-`;` trap stated.
- Accepted: one bounding clause per concept — statement text bounded as the block's non-comment text lines (`;` terminates whatever statement carries it); the v1 taxonomy named as `flowchart` and `sequenceDiagram` (verified: the only kinds the corpus's 28 blocks carry — 22 and 6, all in `design.md` files); unclassifiable blocks never silently skipped, their surfacing design's to pin; the bare-`#` v1 bound declared with edge labels and subgraph titles named as the known residue, the exact region grammar handed to design.
- Accepted: the invocation surface added to the open decisions, tied to the scope decision and the design-stage rule.
- Accepted: a check-outcome-semantics capability bullet added, with posture×severity coherence as its constraint.
- Accepted: the normalization requirement rephrased as "all bare-`#` occurrences present in archived change documents at design time (8 as of this proposal, across 6 documents)" — the count stays evidence in Why.
- Accepted: the before-merge claim hedged — the pull-request leg reviews before merge, its blocking force riding required-check settings outside the tree.
- Accepted: Impact now states the CI step runs the lint itself while the test suite runs under the **Maintainer toolchain** unless design decides otherwise; "matching the zero-runtime" corrected to "zero new dependencies within the **Maintainer toolchain**".
- Accepted: actor restated as "the maintainer, or the CI pipeline acting for them".
- Accepted: the standing convention cited as multi-precedent, #68's **Agent pin gate** row as the named example.
- Accepted: the design-stage-rule bullet now names the config file's rule presence and wording as the testable surface.
- Rejected: none.
- Deferred: none material. Two reviewer risks were resolved by primary-agent verification rather than artifact edits: the docs-site question (archived design documents are staged as site reference pages carrying `<pre class="mermaid">` markup, but no Mermaid renderer is loaded and `zensical.toml` carries no mermaid config — nothing renders publicly today) and the file-type bound (all 28 blocks live in `design.md` files; the scan scope stays all markdown under `openspec/`, now stated in Why and the capability bullet).

## Remaining Risks

- The push-to-`main` leg catches rather than blocks; the pull-request leg is the blocking surface, and its force depends on required-check settings that live in GitHub, not the tree.
- The conditional normalization bullet means the spec's shape depends on design's scope decision — mitigated procedurally: this change authors design.md before the specs delta, so the spec inherits a resolved scope.
- Whole-corpus scope couples the gate to a growing archive forever — a later hazard-class addition can redden untouched archived files; the scope decision now names the trade, and design weighs it.
- All hazard definitions ride the verified Mermaid 11 behavior; a renderer upgrade can move the broken-versus-fragile line — the proposal says so, and design records the verification baseline.
- Corpus drift: the 8-count is evidence at proposal time; design re-scans at its own time so the normalization requirement references occurrences present at design time, not a stale count.
- The staged site copies of archived design documents carry diagram source in `mermaid`-classed markup with no renderer wired today; if one is ever wired, archive hazards gain a public surface — an input to design's scope decision, not a constraint today.
