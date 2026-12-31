## Context

The docs-readability series (#100–#105) lands the 2026-12-23 audit's fixes page by page; this change is the mechanism that outlives it — a **docs style guide** carrying the audit's rule set, plus the wiring that points both authoring populations at it. The maintainer settled the shape in a grill-me interview: the guide is a governed document at `docs/style-guide.md` (never a spec-as-source rule set), a new **self-spec** pins the wiring, the `AGENTS.md` pointer is explicit, the site nav carries the guide in the Maintainers section, and no durable ADR rides the change. The proposal records the full rationale; the specs stage landed the two deltas — `specs/docs-style-guide/spec.md` (six ADDED requirements) and `specs/docs-site/spec.md` (one MODIFIED requirement) — green on the pinned CLI.

Verified pipeline facts the design rests on:

- **The kit discipline engages through `AGENTS.md` alone.** `KIT-MANIFEST.yaml` maps `AGENTS.md` to the merge-guidance class inside the `paths:` copy-list, and the **kit release gate** (`tools/kit_release_gate.py`) treats every `paths:` entry as kit-touching — so the one-line pointer edit triggers the full discipline: PATCH bump of the **kit version file** (1.2.3 → 1.2.4), matching `CHANGELOG.md` entry in the same change, the **kit release** cutting on merge to `main`, the archive-phase gate holding until it publishes, and the advisory **kit reminder** satisfied by the riding bump. Every other touched path — the guide, `CONTRIBUTING.md`, `zensical.toml`, `docs/maintainer.md`, `glossary/technical.md`, the specs — is repo-local, absent from the copy-list.
- **The committed nav is authoritative for docs pages.** `tools/docs_site.py` derives the strict-build config by appending its generated Contributing and Reference sections after the committed `zensical.toml` nav's sections — the committed Maintainers section is where the guide's entry lands, and the docs-site spec's *Site landing page and full navigation* requirement puts every title in configuration, so the page needs no front-matter.
- **The `docs-site` delta rides MODIFIED's restatement semantics.** The pinned CLI's MODIFIED cannot drop or retitle scenarios (verified empirically by the 2026-12-31 change), so the delta restates the full requirement block — all nine scenarios — editing three: the two count-bearing givens (eight → nine docs pages, the style guide named) and the no-drop conclusion (nine → ten pages), plus both Maintainers enumerations (the requirement text and the measurement-page scenario's Then).
- **The *Documentation paths and scaffolding untouched* requirement scopes the docs-site change's own delivery.** Its scenario reads "Given the repository as delivered by this change", and the copy-list it protects includes `.metadex-kit` and `KIT-MANIFEST.yaml`, which every **kit release** bumps — a standing prohibition on all copy-list edits would make the kit mechanism itself a perpetual violation, and #57's `AGENTS.md` edit postdated the spec and rode a normal release. This change moves no docs path and its `AGENTS.md` edit rides the sanctioned route; the requirement keeps standing without a delta.
- **All twenty-one repository ADRs are in force** — no file in `adr/` carries a Supersedes field. The constraining set: ADR-0003 (fenced Gherkin is the single source; `valid: true` gates, step-style warnings are its documented known issue), ADR-0007 (the site builds `docs/` in place), ADR-0008 (workflow conventions route to kit layers — the guide is content-authoring convention for this repository's docs, not kit-layer machinery, which is why it stays repo-local), ADR-0009 and ADR-0010 (the versioned-release discipline the PATCH bump follows), ADR-0013 (reader-experience settings live in configuration), ADR-0014 and ADR-0018 (the guide's relative links into `glossary/` and `adr/` resolve by the **two-tier link rewrite** to staged in-site pages), ADR-0017 (new prose names "HEP Metadex"; identifiers keep the slug), ADR-0020 (this design's Mermaid obeys the **Mermaid lint gate**; the guide's hazard-shaped examples stay inert), and ADR-0021 (the new `docs-style-guide` **self-spec** joins `openspec/specs/` and rides the unfiltered **spec index**).
- **The pointer precedent is issue-authoring's.** Its *Contributor and agent pointers to the template* requirement fixed the shape — a CONTRIBUTING.md section plus an `AGENTS.md` pointer, no new authoring skill — and its *Intent material glossed* requirement fixed the glossary pattern the new spec's sixth requirement mirrors.

Stakeholders: docs-writing **agent harnesses** (read `AGENTS.md` before touching pages), human contributors and reviewers (read `CONTRIBUTING.md`), site readers (gain the Maintainers-section page), adopter maintainers (hand-merge the kit-shipped `AGENTS.md` pointer), and the store maintainers (own the guide and its spec).

```mermaid
flowchart TD
    subgraph ENTRY["Repository entry documents"]
        AG["AGENTS.md<br/>one explicit pointer line<br/>class merge-guidance, kit-shipped"]
        CB["CONTRIBUTING.md<br/>new Documentation Style section"]
    end
    GUIDE["docs/style-guide.md<br/>the docs style guide<br/>each rule with rationale<br/>and a bad and good example"]
    PAGES["docs/ pages<br/>repo-local and kit-owned alike"]
    NAV["zensical.toml committed nav<br/>Maintainers section<br/>titled Docs Style Guide"]
    SITE["The documentation site<br/>strict build green<br/>titles from configuration"]
    DIV["docs/maintainer.md<br/>divergence manifest<br/>AGENTS.md row gains the pointer"]
    KITB["Kit bundle 1.2.4<br/>ships AGENTS.md"]
    NEIGH["Neighboring disciplines<br/>glossary use-when and avoid<br/>Mermaid lint hazard classes<br/>strict build<br/>kit release for kit-owned pages"]

    AG -->|"explicit pointer"| GUIDE
    CB -->|"Documentation Style section"| GUIDE
    GUIDE -->|"governs how pages are written"| PAGES
    GUIDE -.->|"references, never restates"| NEIGH
    GUIDE --> SITE
    NAV --> SITE
    DIV -.->|"re-apply pointers after template sync"| AG
    KITB -.->|"hand-merge at install<br/>adopters drop or repoint"| AG
```

- Boundaries: the wiring context — two entry documents, one governed guide, the nav config that publishes it, and the manifest plus bundle that carry the pointer's durability and distribution; the neighboring disciplines sit outside the guide, referenced only.
- Responsibilities: `AGENTS.md` and `CONTRIBUTING.md` carry discovery; the guide carries the rule set and its boundaries; `zensical.toml` carries publication; the divergence manifest carries the pointer's survival across template syncs; the kit bundle carries the pointer to adopters, whose hand-merge is the accepted trade.
- Key relationship: both authoring populations reach the guide without opening the site — the pointers are entry-document-local; the site nav is publication, not discovery.
- Assumption: the series issues (#100–#105) remain unlanded at implementation time, so the guide governs pages that still violate its rules during the window — by design, the series owns the remediation.
- Open question carried forward: none for this design — the guide's exact prose is implementation-level wording inside the structure D2 records.

## Goals / Non-Goals

**Goals:**

- The guide lands at `docs/style-guide.md` with the audit's rule set — each rule an observable prescription with a one-line rationale and a bad/good example — plus the scope statement and the references-only neighboring-disciplines section.
- Both pointers land and are discoverable without opening the site: the explicit `AGENTS.md` line and the `CONTRIBUTING.md` "Documentation Style" section; the divergence-manifest row extends in the same change.
- The site publishes the guide through a committed-nav Maintainers entry titled "Docs Style Guide", and the `docs-site` delta keeps the published spec's counts and enumerations truthful.
- The **docs style guide** term lands in `glossary/technical.md`; the wiring **self-spec** validates green and joins `openspec/specs/` at archive (ADR-0021).
- The kit discipline rides the change end to end: PATCH 1.2.3 → 1.2.4, changelog entry naming the adopter hand-merge, release on merge, archive gate green after publish.

**Non-Goals:**

- Applying the guide to existing pages — the series issues own that, and opportunistic fixes inside this change are scope creep.
- Mechanical enforcement — a docs-page style lint is a future candidate following #95's pattern.
- Kit-shipping the guide — the issue's named deferred decision; the guide stays repo-local.
- Any change to the site's machinery, staged roots, or link-rewrite tiers; any new authoring skill; any durable repository ADR (D7 records the judgment).

## Decisions

**D1 — The guide is a governed document at `docs/style-guide.md`; the rule set is prose, never spec-as-source.** The rules are review-checkable prescriptions about how prose renders and reads — wrong for Gherkin scenarios, which would turn every wording tune into a spec change and cost the guide its docs-page home on the site. The wiring — existence, pointers, nav, manifest row, glossary — is what needs spec force, and the new **self-spec** carries it. *Alternatives:* a spec'd capability carrying the rules as scenarios (rejected — a content rubric in Gherkin is heavy and unexecutable; the guide loses its audience-facing home); no spec at all (rejected — breaks the repo's **self-spec** pattern and leaves the wiring unenforced).

**D2 — Guide structure: scope first, then the rule set, then boundaries and references.** The page opens with one plain grounding sentence (practicing the audit's own opening rule), states its scope — every page under `docs/`, repo-local and kit-owned alike — then presents the audit's rules as the enumerated source of truth, each with a one-line rationale and a bad/good example, then names the out-of-lane artifacts (README, ADRs, capability specs, the glossary) and closes with the references-only neighboring-disciplines section. Example inertness is mechanical: a bad example that is itself a Mermaid hazard rides a fenced text block — never a live `mermaid` fence, which the **Mermaid lint gate** would flag; a bad example with link- or footnote-shaped markup is written so it cannot resolve — escaped or fenced — because a resolving example link that points nowhere fails the strict build's zero-invalid-links gate, and a resolving footnote marker would render as a real footnote. *Alternative:* inline live markup for maximum render fidelity (rejected — the guide's own examples must not be able to break the gates the change must keep green).

**D3 — Pointer wording and placement follow the house precedent.** The `AGENTS.md` line joins the existing guidance bullets in the file's terse register — "When writing or editing docs pages, follow `docs/style-guide.md`." — mirroring how the current pointers name `docs/intent-prompt-guidelines.md`; no adopter-neutral hedging inside the line (the merge-guidance class, the divergence row, and the changelog note carry the adopter story). The `CONTRIBUTING.md` "Documentation Style" section sits beside "Glossary Discipline" — vocabulary and presentation as sibling disciplines — and links the guide in two or three sentences. The divergence-manifest row's divergence cell gains "the `docs/style-guide.md` pointer" to its enumeration, keeping the row's remedy ("Re-apply every pointer after a template sync") exhaustive. *Alternative:* a hedged pointer line naming the guide as repo-local (rejected — bloats the entry document and hedges a line whose home repository always carries the guide).

**D4 — Site wiring is one committed-nav line; the `docs-site` delta restates the full requirement.** The Maintainers section gains `{ "Docs Style Guide" = "style-guide.md" }` after the Enhancement Measurement entry — the section that already carries the sibling authoring guide — and the delta's MODIFIED block carries all nine scenarios with the three count edits and both enumeration extensions the specs stage landed. The page itself carries no front-matter: the spec puts titles in configuration, and the staging wrapper appends its generated sections after the committed ones, so nothing else moves. *Alternative:* a new top-level nav section (rejected — a one-page section duplicates the audience grouping; the site's Contributing section already exists as a generated section).

**D5 — Kit release rides the change as PATCH 1.2.4 with the adopter note in the changelog.** The pointer line is a wording addition to an existing kit-shipped file — PATCH under the versioning scheme ("fixes and wording"), the shape #110's 1.2.3 and #60's 1.2.1 set for kit-prose additions, with #57's 1.2.0 as the mechanics precedent (an `AGENTS.md` edit rides a release). The `CHANGELOG.md` entry lands under Added in the 1.2.4 section, names the pointer, and words the adopter story: the pointer rides a merge-guidance file, and an adopter whose repository carries no guide drops or repoints the line at hand-merge time. The release cuts when the change merges to `main`; the archive-phase **kit release gate** holds until it publishes. *Alternative:* MINOR for the new pointer (rejected — no new kit component ships; the guide itself is repo-local and absent from the bundle).

**D6 — The self-spec pins structure, not counts; the glossary entry rides the *glossed* pattern.** The `docs-style-guide` spec's six requirements pin the guide's existence and structural properties (observable rules, rationale, bad/good example, the enumerated list as source of truth), the pointers, the nav entry, the manifest row, and the term — never a rule count, so the spec does not import the count-staleness the `docs-site` delta is busy fixing. The **docs style guide** term lands in `glossary/technical.md` — repository documentation machinery, beside **documentation site** — with definition, use-when, and avoid guidance (use for the governed rule set for docs pages; avoid for the site, the series changes, or adopter-local style guides). *Alternative:* pinning "the audit's eight rules" in the spec (rejected — the next rule addition would stale the spec for no enforcement gain; the guide's own list is the authority).

**D7 — No durable ADR; the change-local review manifest records the judgment.** The change composes existing patterns — governed document, wiring **self-spec**, explicit pointers, divergence manifest, PATCH release — without introducing a mechanism future changes must honor as architecture. The durable forces are already carried: the spec binds the wiring, the divergence manifest binds the pointer's survival, and the kit release discipline binds the distribution. A future promotion of the guide to spec-as-source, or a decision to kit-ship it, is an ordinary change away — no superseding-ADR ceremony is needed to revisit either. *Alternative:* a durable ADR recording "governed document, not spec" (rejected — the first ADR for a content-placement choice rather than an architectural mechanism; ADR-0021's placement question was forced by an in-flight conflict, and nothing here binds the way that did).

## Risks / Trade-offs

- [The kit-shipped pointer dangles in adopter repositories that carry no guide] -> The changelog entry words the hand-merge remedy explicitly; the merge-guidance class makes the adopter's drop-or-repoint a sanctioned edit, and kit-shipping the guide is the issue's named deferred decision.
- [The `docs-site` delta's hardened counts go stale with the next docs page] -> Inherent to count-bearing scenarios, accepted and recorded; the new self-spec pins structure rather than counts precisely to avoid re-importing the defect.
- [The series window: the guide governs pages that still violate its rules until #100–#105 land] -> The out-of-scope statement names the window; review holds the line against opportunistic page fixes inside this change.
- [A future verification reads *Documentation paths and scaffolding untouched* as a standing prohibition on copy-list edits] -> The scoping argument is recorded in the proposal and here; if it ever fails verification, that requirement gets its own clarifying delta in a follow-up change.
- [The guide's own prose violates one of its rules] -> The reviewer checks the guide against its own rule set — the self-spec's reviewer scenario makes that an observable verdict, and the guide's opening sentence practices the opening rule.

## Migration Plan

Implementation rides the issue branch under the change lifecycle — planning artifacts merge to `main` first, then the implementation PR, then archive:

1. Write `docs/style-guide.md` (D2's structure; the eight rules with rationale and inert bad/good examples).
2. Add the `AGENTS.md` pointer line; extend the divergence-manifest row in `docs/maintainer.md`; add the `CONTRIBUTING.md` section; add the `zensical.toml` nav entry (D3, D4).
3. Add the `glossary/technical.md` term row (D6).
4. Bump `.metadex-kit` to 1.2.4 and land the `CHANGELOG.md` entry (D5).
5. Validate at every step: `openspec validate` green, `uv run tools/mermaid_lint.py` over the corpus green, `uv run tools/docs_site.py build` strict-green over the new page and nav entry.
6. Merge the implementation PR at the human review gate; the release cuts on merge; archive after the **kit release gate** confirms containment.

Rollback: revert the merge commit — the release workflow creates tags and releases only and never commits, so a reverted change leaves the 1.2.4 release published but unreferenced; a subsequent kit-altering change supersedes it. No data, schema, or persisted state moves.

## Open Questions

None blocking. Implementation-level wording — the guide's exact prose, the pointer line's final phrasing, the changelog entry's sentences — lands inside the structures D2, D3, and D5 record. No in-force ADR needs revisiting: the change sits inside ADR-0008's layering (repo-local content convention, merge-guidance pointer), and the adr stage records the D7 judgment in the change-local review manifest.
