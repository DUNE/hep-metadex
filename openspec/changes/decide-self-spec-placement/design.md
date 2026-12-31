## Context

The two-channel model — specs read-only through the **OpenSpec Store** (channel 1), **workflow scaffolding** by versioned **kit release** (channel 2) — is sound and untouched by this change; what moves is one decision record and the wording that still contradicts the story #72 aligned: the `bootstrap-command` spec's "template install" carriage, the `experiment-references` spec's "each **common capability**" index framing, the `governance.md` Decision Rights parenthetical, and the intros' store-purpose phrase. The maintainer settled the open decisions in a grill-me interview and at the specs stage: the placement decision confirms the status quo — **self-specs** stay in `openspec/specs/` and the injected **spec index** stays unfiltered — and the governance row's subject is generalized in place.

Verified pipeline facts the design rests on:

- **The Stores injection is unfiltered.** The published Stores documentation's read-specs-from-another-store section states a reference injects "an index of the referenced store's specs, each with a one-line summary and the exact command to fetch it" — re-verified against the live docs for this change, not inherited from #72. No filtering mechanism exists anywhere on the page; a `references:` entry carries only a store id and an optional remote.
- **The pinned CLI's delta semantics forced one landing shape.** Verified empirically at the specs stage on OpenSpec CLI 1.16.0: a MODIFIED requirement cannot drop or retitle a scenario (the omission check errors, and it follows RENAMED), and a requirement cannot be REMOVED and re-ADDED under the same name. The one green vehicle for the *A template install carries the command* retitle is REMOVED *Kit-shipped command* + ADDED under a new name — the maintainer approved it, and the delta validates green.
- **No in-force ADR is revisited.** All twenty repository ADRs are in force — no file in `adr/` carries a Supersedes field. ADR-0001's channel-1 operative wording is the generic "spec index", not a common-capability-only index, so confirming what rides channel 1 supersedes nothing. The constraining set: ADR-0001 (channels stand), ADR-0002 (governance text stays **org-neutral**), ADR-0003 (the `valid: true` gate; fenced-Gherkin step warnings are its documented known issue), ADR-0009 and ADR-0012 (the versioned-release carriage the wording aligns to), ADR-0014 (the new ADR joins the staged **reference content** corpus), ADR-0017 (new prose names "HEP Metadex"; identifiers keep the slug), ADR-0020 (this design's Mermaid obeys the lint).
- **No kit discipline engages.** None of the touched paths — the change-dir deltas, `README.md`, `docs/index.md`, `docs/governance.md`, `openspec/specs/`, `adr/` — are on `KIT-MANIFEST.yaml`'s copy-list: no **kit version file** bump, no **kit release**, no **kit release gate** hold at archive, and the advisory **kit reminder** never fires.
- **The edits are reader-visible site-wide.** `docs/` builds in place; `openspec/specs/` and `adr/` stage as **reference content** (ADR-0014) — so the corrected `bootstrap-command` and `experiment-references` pages replace the staged pages that still teach the stale wording, and the new ADR becomes a site page the moment it lands. The strict build (zero invalid links and anchors) gates every pull request.
- **The order risk is real but bounded.** #70 — the common-capability workstream — is in flight and edits the same README/index intro region this change qualifies; a file-level merge conflict is possible, and the story is order-agnostic either way: whichever change lands second, the index carries **self-specs** and **common capability** specs alike.

Stakeholders: store maintainers (own the decision and the ADR), **experiment repository** maintainers (read the injected index at change time — its framing now matches what they receive), HSF evaluators (read the governance page and the staged spec pages), and contributors (cite the specs whose wording this change corrects).

```mermaid
flowchart TD
    subgraph HM["HEP Metadex — the OpenSpec Store"]
        SPECS["openspec/specs/<br/>self-specs and common capability specs alike<br/>(placement confirmed: they stay together)"]
        ADRS["adr/<br/>the new placement ADR<br/>(recorded by this change)"]
        KIT["workflow scaffolding<br/>schema, skills, commands, subagents"]
        PAGES["the edit surfaces<br/>bootstrap-command and experiment-references deltas<br/>governance.md Decision Rights row<br/>README and docs/index intros"]
    end
    EX["Experiment repository<br/>references: hep-metadex"]
    READ["Readers<br/>experiment maintainers · HSF evaluators · contributors"]
    SPECS ==>|"channel 1 — spec index injection<br/>(every published spec, unfiltered)"| EX
    KIT ==>|"channel 2 — versioned kit release<br/>(semver bundle at bootstrap)"| EX
    PAGES --> READ
    HM -.->|"specs and ADRs stage as reference content (ADR-0014)"| READ
```

- Boundaries: the system context — the store, its two outbound channels, and the reading surfaces this change rewords; the mechanism arrows (channels) are untouched, only prose and one decision record move.
- Responsibilities: channel 1 carries every published spec — the placement decision confirms what already rides it; channel 2 carries the kit bundle only; the edit surfaces sit on the store side, not the distribution side.
- Key relationship: the deltas and the new ADR are **reference content** — readers see the corrected wording on the published site, not only in the repository.
- Assumption: #70 remains in flight at implementation time; the order-agnostic wording holds under either landing order.
- Open question carried forward: none for this design — the ADR's final text is the adr stage's, within the shape D7 records.

## Goals / Non-Goals

**Goals:**

- The placement decision lands as a new durable repository ADR whose decision statement binds future changes — none relocates **self-specs** out of `openspec/specs/` or introduces index filtering without a superseding ADR — and which supersedes nothing.
- The two spec deltas land the issue's named residuals with `openspec validate` green on the pinned CLI, the `bootstrap-command` retitle riding the REMOVED+ADDED vehicle the maintainer approved.
- The `governance.md` row and the intros name both categories of the store's published specs — **self-specs** alongside **common capability** specs — in place, without duplicating existing sentences or touching #70's launch sentence.
- Every new sentence follows ADR-0017 (prose renders "HEP Metadex"; identifiers keep the slug) and the staleness discipline (no spec counts, no issue numbers in durable claims); the change is order-agnostic against #70.

**Non-Goals:**

- Any mechanism change — store layout, index filtering, `store.yaml` — the decision confirms the status quo and prescribes nothing.
- The first **common capability** content (#8, #70) and the README launch sentence it will rewrite.
- The historical ADR records that still say "template install" — immutable; ADR-0009 already records the refinement.
- Any kit-owned file, any **kit release**, and any acceptance-suite scaffolding — the store is zero-runtime; the validation gate and the strict build are the checks.

## Decisions

**D1 — Placement: self-specs stay in `openspec/specs/`; the index stays unfiltered; recorded as the next repository ADR, superseding nothing.** The injection is unfiltered by upstream design (re-verified), so filtering has no supported mechanism today; relocating **self-specs** to a non-canonical directory would take them outside `openspec validate`'s coverage (ADR-0003's gate) and outside ADR-0014's staged roots; the index's cost to experiments is one-line summaries and fetch commands, not full spec text; and the **self-spec**/**common capability** glossary terms already carry the distinction. *Alternatives:* a separate self-specs directory (rejected — escapes the validation gate and the staged reference corpus, and grows a second spec tree to govern); index filtering (rejected — no upstream mechanism; a custom filter would be new machinery the store must maintain); `store.yaml` metadata marking specs self vs common for some future CLI filter (rejected — metadata without a consumer is speculative; the ADR's revisit trigger covers it). *Supersession basis:* ADR-0001's channel-1 wording is the generic "spec index" — the decision extends nothing, it records what the channel already carries.

**D2 — The `bootstrap-command` delta lands as REMOVED *Kit-shipped command* + ADDED *Kit command carriage*.** The pinned CLI's MODIFIED semantics are scenario-append-only (verified empirically; the omission check errors on any dropped or retitled scenario and follows RENAMED), and REMOVED+ADDED under the same name is forbidden — so the wholesale replacement is the only green vehicle for the retitle, with the maintainer's approval recorded at the specs stage. The new name is mechanism-neutral — "Kit command carriage" describes the requirement's subject, not the current mechanism wording, so a future wording shift never stales the name. The REMOVED block's Reason/Migration record the constraint and the re-addition honestly. *Alternatives:* MODIFIED keeping the stale scenario (rejected — the issue's named residual survives verbatim in the published spec); RENAMED + MODIFIED (rejected — the omission check follows the rename); waiting for a CLI upgrade to enable scenario retitles (rejected — unbounded timing against a decision due before #70 lands, and the pinned CLI is the gate).

**D3 — The `experiment-references` delta lands as MODIFIED with its scenario kept and one scenario added.** Additions are legal under MODIFIED's append semantics, so the requirement's framing is restated — every published spec, **self-specs** and **common capability** specs alike, preserving the one-line-summary and exact-fetch-command tail verbatim from the current requirement (the upstream docs' own injection wording) — while the existing scenario keeps standing and a new scenario pins the property the placement decision confirms: a connected store's **self-specs** arriving in the injected index. *Alternative:* restating the existing scenario instead of adding one (rejected — the unfiltered property would carry no observable example; the requirement's new clause would be untested).

**D4 — The `governance.md` row's subject is generalized in place.** The row names the store's specs and changes — **self-specs** and **common capability** specs alike — keeping the parenthetical (the store's `openspec/specs/` and `openspec/changes/`) and the decider (store maintainers; **write-back** stays the proposal path for common capability improvements). *Alternatives:* splitting into two rows (rejected — the same decider holds for both categories; a second row carries no new decision right); dropping the parenthetical (rejected — self-spec decision rights would go unnamed on the page). The edit stays **org-neutral** (ADR-0002).

**D5 — The intros' qualifier names both categories without collateral edits.** The store-purpose phrase in `README.md` and `docs/index.md` gains a qualifier acknowledging the store's **self-specs** alongside its **common capability** specs; the qualifier must not duplicate the README's existing self-specs sentence, and the adjacent launch sentence stays #70's to rewrite. New prose follows ADR-0017 and keeps the phrase's glossary links. *Alternative:* rewriting the whole intro paragraph (rejected — the deliverable is a qualifier, and the paragraph's channel-2 wording is already correct from #72).

**D6 — No new ADR citations from the edited pages.** The Decision Rights table's rows carry no inline ADR citations (the page cites ADRs in its surrounding prose), and the intros are front-door prose that links glossary terms, not decision records. The new ADR reaches readers where every other ADR does: the site's Reference section, staged by ADR-0014's pass. *Alternatives:* citing the ADR from the governance row (rejected — breaks the table's citation-free style); citing it from the intros (rejected — front-door brevity; the glossary links already carry the story).

**D7 — The ADR's shape: house format, binding decision statement, named revisit triggers, companion glossary reference.** The durable ADR (the next in `adr/`'s sequence) follows the house format — Status, Date, Context and Problem Statement, Considered Options, Decision Outcome, Consequences — with a decision statement future changes can be held to (D1's binding form) and consequences naming the accepted trade (the injected index grows with every **self-spec** — one-line noise, accepted) plus the revisit triggers: **experiment repository** maintainers reporting index noise as a workflow problem, or a future OpenSpec CLI offering native filtering. It lands with its companion glossary-reference file in `adr/`, matching the recent ADR pairs. The adr stage owns the final text within this shape.

## Risks / Trade-offs

- [#70 lands concurrently and both changes edit the README/index intro region] -> A file-level merge conflict is possible; the edits touch adjacent sentences, so the conflict resolves trivially, and the story is order-agnostic — whichever lands second, the index carries **self-specs** and **common capability** specs alike, and neither change's claims become false.
- [The new ADR's links break the strict build] -> The ADR cites existing artifacts (glossary terms, the in-force ADRs, the Stores documentation); the strict gate fails the pull request on any invalid link or anchor, and the remedy is the ADR's own text — ADR-0014's remedy charter forbids staged-source edits for the site's sake.
- [The REMOVED+ADDED shape reads as heavier than a wording fix] -> The REMOVED block's Reason/Migration state the CLI constraint and the unchanged normative content explicitly, so reviewers and future archaeologists see a retitle riding the only green vehicle, not a deprecation; `openspec validate` is green on the pinned CLI.
- [A future CLI upgrade changes delta semantics] -> REMOVED and ADDED are standard delta operations that later CLIs continue to honor; if a future CLI adds scenario-rename support, nothing migrates — the published requirement already reads correctly.
- [The unfiltered-injection claim drifts upstream (the Stores feature is beta)] -> Re-verified for this change against the live docs; the ADR's revisit triggers (D7) are the standing hedge, and the decision statement binds only future changes to a superseding ADR — it cannot freeze upstream behavior.

## Migration Plan

No data, configuration, or mechanism migration exists. The deltas, doc edits, and the new durable ADR (with its companion glossary reference and the change-local `adr.md` manifest) land as the implementation PR on branch `87-decide-self-spec-placement`; merging to `main` republishes the **documentation site** automatically and swaps the staged spec pages for their corrected versions. Rollback is a revert of the merge. Archive merges the deltas into the published specs and syncs the main specs; the **kit release gate** does not engage (no kit-owned path is touched), and `Closes #87` lands only in the archive-phase commit.

## Open Questions

- None that block implementation. The adr stage owns the durable ADR's final text within D7's shape; the exact intro-qualifier and governance-row sentences are implementation detail within D4/D5's settled directions; and no in-force ADR is revisited by this design — the placement decision records what ADR-0001's generic "spec index" wording already carries, so the new ADR supersedes nothing.
