# Council Notes: proposal

## Author Summary
The adversarial-author drafted the full proposal from the issue #106 intent material, the nine maintainer-settled grill-me decisions, and verified repository grounding (AGENTS.md and its divergence row, CONTRIBUTING.md sections, zensical.toml nav, the docs-site spec's count-bearing scenarios, KIT-MANIFEST classes, the kit release gate's copy-list semantics, and the issue-authoring pointer precedent). The draft covered the guide artifact, both pointer wirings, the nav entry, the new self-spec, the docs-site delta, the glossary entry, and the kit release the AGENTS.md edit triggers. The author corrected a bad grounding fact (AGENTS.md carries 6 bullets, not 8) by avoiding any count, and left the measurement-scenario member list and the nav-entry position to the specs stage.

## Reviewer Challenges
- The draft claimed the docs-site *Documentation paths and scaffolding untouched* requirement "keeps standing" while editing `AGENTS.md` — a copy-list path the requirement appears to protect — without confronting the conflict.
- The draft deferred whether the measurement-page scenario's Maintainers member list gains the guide, while already treating the same enumeration as exhaustive elsewhere — internal inconsistency and guaranteed specs-stage churn.
- The draft justified the PATCH bump with "#57's precedent" while citing its release as 1.2.0 — a MINOR — a self-contradicting citation.
- The #76 composition claim and the audit's date were unverifiable from the excerpts the reviewer received.
- Hardening "the audit's eight rules" into the new self-spec re-imports the count-staleness defect the change exists to fix.
- The example-hazard constraint covered Mermaid fences but not link/footnote-shaped examples that could fail the strict link-validation gate.
- The shipped-pointer trade-off deserved an actionable changelog note for adopters, and the series-sequencing window (guide lands before the series applies it) deserved an explicit non-goal so reviewers don't fix existing pages opportunistically.

## Resolutions
- Accepted: the proposal now states the scoping argument for *Documentation paths and scaffolding untouched* explicitly — the requirement scopes the docs-site change's own delivery ("Given the repository as delivered by this change"), the copy-list it names includes `.metadex-kit` and `KIT-MANIFEST.yaml` which every kit release bumps, and #57's post-spec AGENTS.md edit rode a normal release — so the requirement keeps standing and the edit rides the kit release discipline.
- Accepted: the proposal commits that the docs-site delta extends both Maintainers enumerations — the requirement text's and the measurement-page scenario's Then — with no deferral.
- Accepted: the PATCH precedent is now #110's 1.2.3 and #60's 1.2.1 (kit-prose PATCH releases); #57's 1.2.0 is cited only for the mechanics (an AGENTS.md edit rides a release).
- Accepted: the #76 composition claim stays — it is the issue's own Context framing (the reviewer's prompt lacked that section) — and the proposal adds the no-ordering-constraint note (neither issue gates the other).
- Accepted: the audit is cited traceably — recorded in the series issues' Provenance sections and this issue's intent material, no standalone artifact, which is the gap the change closes; the 2026-12-23 date is the issue's own and was cross-checked against #100.
- Accepted: the self-spec pins structure (observable rules, one-line rationale, bad/good example, the guide's enumerated list as source of truth), not a rule count.
- Accepted: the example-inertness constraint now covers link- and footnote-shaped example markup alongside Mermaid fences.
- Accepted: the changelog entry words the adopter story (drop or repoint the pointer at hand-merge time), and the out-of-scope bullet names the series window as a non-goal.
- Rejected: adopter-neutral hedged wording inside the AGENTS.md pointer line itself — the maintainer settled an explicit pointer, house AGENTS.md lines are terse, and the merge-guidance class plus the divergence row plus the changelog note carry the adopter story; recorded as a remaining risk instead.

## Remaining Risks
- The shipped `AGENTS.md` carries a pointer that dangles in adopter repositories until they write their own guide or drop the line; the changelog note mitigates but cannot remove it — kit-shipping the guide is the deferred remedy.
- The scoping reading of *Documentation paths and scaffolding untouched* is argued from the requirement's own scenario text and repository history, not from an explicit statement; a future verification could still read it as a durable prohibition, in which case that requirement needs its own delta in a follow-up change.
- The docs-site delta's hardened counts (nine docs pages, ten pages) go stale with the next docs page — inherent to count-bearing scenarios, accepted and recorded.
