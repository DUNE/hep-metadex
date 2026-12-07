## Context

The two-channel model — **common capability** specs read-only through the **OpenSpec Store** (channel 1), **workflow scaffolding** by versioned **kit release** (channel 2) — is sound; its telling is not. The 2026-12-05 audit (issue #72, rooted in the proposal) found the landing page teaching the superseded mechanism, channel 2 carrying two names on single pages, no contributor content-routing rule, and the "no common capability specs" claim unreconciled with what `openspec/specs/` publishes. This change is documentation alignment: it edits the story, never the mechanism.

Verified pipeline facts the design rests on:

- **The six target files are all repo-local.** `KIT-MANIFEST.yaml` claims as kit-owned: `.agents/skills/`, `.opencode/commands/hep-metadex-bootstrap.md`, `.opencode/agent/`, `openspec/schemas/intent-driven/`, `opencode.json.example`, `AGENTS.md` (merge-guidance), `docs/intent-prompt-guidelines.md`, `docs/harnesses/`, `.github/workflows/validate.yml`, `.github/ISSUE_TEMPLATE/`, `.metadex-kit`, `KIT-MANIFEST.yaml`. None of README.md, `docs/index.md`, `docs/setup.md`, `docs/hsf-affiliation.md`, CONTRIBUTING.md, `glossary/technical.md` is on that list — so no **kit version file** bump, no release, no **kit release gate** hold at archive, and the advisory **Kit reminder** never fires.
- **The Stores injection is unfiltered.** A **Store reference** injects "an index of the referenced store's specs" (OpenSpec Stores documentation, read-specs-from-another-store) — verified against the published docs, not inferred. The HEP Metadex store's index therefore carries its self-specs today, common capability specs alongside them as they land.
- **The published spec set grows.** `openspec/specs/` currently publishes thirteen machinery-describing specs; the issue's audit counted twelve. Any count in prose is stale on arrival — the reframed claims describe the category distinction, not the census.
- **The setup.md store-layout table carries the conflation in three rows.** `openspec/specs/` — "the store's published common capability specifications"; `openspec/changes/` — "In-flight common-spec changes" (this change itself is a store change, not a common-spec change); and the `.agents/`, `.opencode/`, `AGENTS.md`, `docs/` row — "(the kit release channel)", which implies all of `docs/` rides the kit channel when only `docs/intent-prompt-guidelines.md` and `docs/harnesses/` are kit-owned.
- **The edits are reader-visible site-wide.** `docs/` builds in place and `glossary/` and `openspec/specs/` stage as **reference content** (ADR-0014) — including the `bootstrap-command` spec page, which keeps saying "template install" until the follow-up issue lands: a visible, accepted residual. The strict build (`zensical build --strict`, zero invalid links and anchors) gates every PR, so prose-only edits to existing rows and sentences cannot silently break the site.
- **Governing specs constrain without being edited.** The `docs-site` spec pins `docs/index.md` as the landing page and the spec-required doc paths in place; the `governance-docs` spec requires CONTRIBUTING.md's "Where Decisions Live" to keep referencing ADR-0008 and the hsf-affiliation checklist rows to keep mapping every required guideline; the `adopter-onboarding` capability's quick-start requirement already demands the versioned-release framing the README intro will now match.
- **New prose renders the project name.** ADR-0017: prose says "HEP Metadex" while identifiers keep the slug — every replacement sentence in this change follows it (the stale sentences being replaced predate the convention).
- **The audit's history is verified.** The archived `2026-11-18-add-versioned-kit-releases` change's documentation sweep covered README, setup, usage, and maintainer — never `docs/index.md`, which the docs-site change had created nine days earlier. Root cause confirmed, not assumed.

All seventeen repository ADRs are in force (none supersedes another); the constraining set is ADR-0001 (two channels), ADR-0008 (kit-layer routing), ADR-0009 (versioned kit releases — already records the mechanism refinement this change propagates to the landing page), ADR-0003 (validation gate), ADR-0014 (reference staging), and ADR-0017 (prose naming). No in-force ADR is revisited by this design.

Stakeholders: HSF evaluators and adopter maintainers (read the landing page first), contributors (need the content-routing rule), **experiment repositories** (no behavior change — the injected index is exactly what it was), and store maintainers (own the follow-up issue this change files).

```mermaid
flowchart TD
    subgraph HM["HEP Metadex — the OpenSpec Store"]
        SPECS["openspec/specs/<br/>self-specs today (machinery descriptions)<br/>common capability specs — none landed yet"]
        KIT["workflow scaffolding<br/>schema, skills, commands, subagents"]
    end
    EX["Experiment repository<br/>references: hep-metadex"]
    SPECS ==>|"channel 1 — spec index injection<br/>(all the store's specs, unfiltered)"| EX
    KIT ==>|"channel 2 — versioned kit release<br/>(semver + SHA256SUMS at bootstrap)"| EX
    EDITS["This change edits the story, not the mechanism —<br/>README, docs/index.md, docs/setup.md, hsf-affiliation.md,<br/>CONTRIBUTING.md, glossary/technical.md<br/>(all repo-local; no kit-owned path)"]
    READ["HSF evaluators · adopter maintainers · contributors"]
    EDITS --> READ
    HM -.->|"glossary and specs stage as reference content (ADR-0014)"| READ
```

- Boundaries: the diagram is the system context — the store, its two outbound channels, and the reading surfaces this change rewords; the mechanism arrows (channels) are untouched, only the prose describing them moves.
- Responsibilities: channel 1 carries every published spec (self-specs included — the unfiltered injection the corrected **spec index** definition will state); channel 2 carries the kit bundle only.
- Key relationship: the six edited files sit on the reading side, not the distribution side — the diagram makes visually explicit why no kit discipline engages.
- Assumption: #70's workstream remains in flight at planning time; the design's ordering risk below covers both landing orders.
- Open question carried forward: whether self-specs belong in the published specs directory at all — the follow-up issue owns it (see Open Questions).

## Goals / Non-Goals

**Goals:**

- The landing page teaches the ADR-0009 mechanism, matching the README and `docs/setup.md` word-for-word on the mechanism sentence.
- Channel 2 carries one name in live prose — "versioned kit release" — with the release mechanism stated where the channel is introduced: README intro, `docs/index.md` intro, the `docs/hsf-affiliation.md` applicability bullet, and the workflow scaffolding glossary term's Use When column.
- A contributor reading CONTRIBUTING.md's "Where Decisions Live" — or an adopter reading setup.md's two-channels section — can answer "where does this new content go": common capability content rides the store via **write-back**, workflow machinery rides ADR-0008's kit layers, repo-local material rides neither.
- The self-spec vs common capability distinction is nameable (a new glossary term), stated where the claims conflated them (setup.md's layout table, the README launch claim), and the **spec index** definition matches the actual Stores behavior.
- Every claim the edits assert is durable: no spec counts, no issue numbers, order-agnostic against #70.

**Non-Goals:**

- Any capability spec edit — including the `bootstrap-command` spec's "template install" phrasing and the `experiment-references` spec's "each common capability" index framing (follow-up issue owns both).
- Any kit-owned file; any **kit version file** bump or release; anything the **Kit reminder** would flag.
- The ADR records (historical; ADR-0009 already records the refinement).
- The `governance.md` Decision Rights parenthetical (follow-up issue owns it).
- The first common capability content (#8, #70) and any mechanism change — store layout, spec-index filtering, `store.yaml`.
- Generated site output (`site/`, `.site-src/`) — regenerated by the build, never hand-edited.

## Decisions

**D1 — Channel 2's canonical name in live prose: "versioned kit release."** The alternative — retaining "template install" as the channel's name while stating the release mechanism — keeps the ambiguity seed the audit found and keeps "template" overloaded against the upstream intent-driven template relationship the divergence manifest protects. The chosen name follows ADR-0009's decision and the existing Kit release glossary term, and it is already the accurate body text on the same pages the intros contradict. Historical ADRs and the capability specs keep their phrasing (out of scope); live prose stops using theirs.

**D2 — The content-routing rule lands in both CONTRIBUTING.md and setup.md; governance.md untouched.** "Where Decisions Live" is where a contributor already looks (and where `governance-docs` requires the ADR-0008 reference to remain — the new passage extends the section, never replaces it); setup.md's two-channels section is where an adopter meets the channels and already closes with a write-back note the new paragraph builds on. One home only would under-serve the other audience. governance.md's Decision Rights is about who decides, not what rides where — its conflation-bearing parenthetical joins the follow-up issue instead of this change's edit set.

**D3 — The self-spec category is a new glossary term in `glossary/technical.md`, plus wording fixes; no counts.** The issue's rules require a new term to land in `glossary/` with Use When/Avoid guidance, and a named category is what prevents re-conflation after this change. Placement in technical.md: the term describes the store's publication mechanics, its nearest neighbor is the **spec index** entry it complements, and the entry cross-references **common capability** (domain.md) as its contrast. Wording-only was rejected — an unnamed distinction is a distinction the next sweep re-finds.

**D4 — The change declares `skip_specs`.** No capability boundary is crossed: the fixes align documentation with requirements the published specs already carry, and a new self-spec describing documentation accuracy would grow the very unfiltered injected index this change documents — the anti-recursion argument. Precedent: `2026-11-09-adopt-python-uv-toolchain` declared `skip_specs` when its work crossed no boundary.

**D5 — Reframed claims carry no counts and no issue numbers.** The issue itself counted twelve self-specs against the tree's thirteen; the README's current "the first is the immediate follow-up change" hard-codes a moment in flight. The reframed launch sentence describes the durable distinction (self-specs published, no common capability spec landed yet) and leaves the countdown to the change that lands the first common capability.

**D6 — The residuals are bundled into one follow-up issue, filed with the intent-material template.** Self-spec placement (the mechanism question), the two capability specs' wording, and the governance.md parenthetical share one owner and one decision thread; the follow-up flags that a placement decision ideally lands before the first common capability joins the unfiltered index, so the corrected pages are not re-edited twice.

## Risks / Trade-offs

- [The staged `bootstrap-command` spec page keeps teaching "template install" on the published site after this change] -> Accepted residual, named in the proposal and here so review accepts it consciously; the follow-up issue owns the spec-side wording. The canonical-name goal is scoped to live prose and achieved there completely.
- [The corrected **spec index** definition contradicts the `experiment-references` spec's "each common capability" wording] -> Known divergence, stated in the proposal: the glossary matches the verified Stores behavior; the spec wording stays untouched (out of scope) and the follow-up issue owns it. The glossary is the terminology authority; the spec's requirement is about injection occurring, which both wordings satisfy.
- [#70 lands first, making "no common capability spec has landed yet" false on this change's merge] -> Order-agnostic by construction: whichever change lands second rewrites the launch sentence, and the self-spec vs common capability distinction holds in both orders (D5).
- [New routing prose in "Where Decisions Live" drifts from the `governance-docs` requirement] -> The passage extends the section without touching the ADR-0008 reference; the deliverables sweep in the task list verifies the reference remains and the checklist rows still map every guideline.
- [Table-row edits break the strict site build] -> Edits are prose within existing rows — no links or anchors added or removed; `zensical build --strict` gates the PR regardless.
- [New sentences regress the ADR-0017 naming convention] -> Every replacement sentence renders "HEP Metadex" in prose; the deliverables sweep checks the new wording explicitly.

## Migration Plan

Documentation-only: the edits land as the implementation PR on branch `72-clarify-two-channel-docs`, merge to `main` republishes the **documentation site** automatically (`docs.yml`), and rollback is a revert of the merge — no data, configuration, or mechanism migration exists. The follow-up issue is filed during apply with the intent-material template and links back to issue #72 as provenance. Archive proceeds without the **kit release gate** (no kit paths touched); `Closes #72` lands only in the archive-phase commit.

## Open Questions

- **Self-spec placement** — whether self-specs belong in the store's published specs directory (and whether the injected index should ever be filtered) is deliberately unanswered here: the change documents what is, and the follow-up issue owns the mechanism question, flagged to decide before the first common capability joins the index. No in-force ADR needs revisiting in the meantime; ADR-0009 already records the mechanism refinement this change propagates, so no new repository ADR is warranted (the adr stage records the review).
