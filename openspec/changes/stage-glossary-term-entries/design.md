## Context

The **documentation site** publishes exactly as the #116 change (stage-changelog-in-site) left it: `tools/docs_site.py` stages `docs/` plus the four reference roots and the two single-file roots into `.site-src/` (every staged page mirroring its repository path under `reference/`), rewrites every relative inline link by the **two-tier link rewrite**, derives the generated navigation — Contributing, then Reference with its Glossary, ADRs, Specifications, and Change Archive subsections — and drives `zensical build --strict`; CI gates every pull request and every push to `main` on that build and deploys to GitHub Pages from `main` only. The glossary pages stage as flat four-column tables — 22 technical terms and 12 domain terms in insertion order — and because the theme's right-side "On this page" panel is heading-driven and a glossary page carries only its H1, the panel renders empty: readers can neither jump to a term nor scan alphabetically. The proposal settles the shape (site-only ordering, staging-time transform, staged copy only, sources unedited, loud failure, strict gate green) and delegates the details this design owns: the term block's final shape (recorded direction: tabular key/value block), the exact sort-key details (recorded direction: casefolded, prefix-ordered, defined hyphen handling), the heading level (recorded direction: H2), the input-identification rule, the duplicate check's scope, and the anchor-collision question review surfaced.

Grounding for what follows, verified against the repository this change was planned in:

- `tools/docs_site.py` today: `stage_reference_root` walks one root's files, and `_stage_markdown_page` copies each Markdown page through `rewrite_page_links(text, repo_url, repo_path)` — read, rewrite, write; the source is only ever read. Glossary pages flow through this shared path like every reference page, staging byte-identical to their sources except rewritten links. The glossary root is one of `_IN_SITE_ROOTS` (`"glossary/"`), and `_stages_as_reference_page` stages any `.md` under it except the `council.md` and `glossary-reference.md` companions — `glossary/` holds exactly two `.md` files today, the two term tables.
- Corpus facts: both tables carry the header `| Term | Definition | Use When | Avoid |`; nothing follows either table; term cells are plain text (no links, no bold — bold markers live in the content columns); the corpus carries hyphenated terms (Self-spec, Write-back, Two-tier link rewrite, Change-time work, Org-neutral); no two terms within either file share a casefolded key, and no term appears in both files.
- Mirrored geometry: a glossary page's relative `../adr/...md` links pass through the rewrite byte-identically today — staged at `reference/glossary/<name>.md`, the link already resolves to the staged ADR page, so `_resolve_link_target` returns None. This passthrough, and the nav-title rule (`_first_h1_title` reads the staged page's first heading, which must stay the page's H1), both depend on the page's repository path and H1-first shape — the transform must preserve both.
- TOC empirics, verified on the built `site/`: the measurement page's "On this page" panel (`md-nav--secondary`, `data-md-component="toc"`) lists H2 anchors and H3 anchors alike with no TOC-depth key set — `zensical.toml` configures no depth, and the features the panel needs (`toc.follow`, `navigation.tracking`) are enabled. The recorded H2 direction therefore needs no theme configuration.
- No source anywhere in the corpus links into a glossary page with a fragment (grep-verified), so the restructuring displaces no existing anchor, and no source-side link depends on the table layout.
- Kit ownership: `.agents/skills/glossary/` is kit-owned — its mandated table format stands, and the transform must not require changing it; `tools/`, `zensical.toml`, `glossary/`, and `openspec/specs/` are repo-local, absent from the `KIT-MANIFEST.yaml` copy-list; `.github/workflows/docs.yml` triggers on every pull request and every push to `main`.
- All twenty ADRs are in force (every one Accepted, none carrying a Supersedes field). ADR-0014 and ADR-0018 own the staging pass's presentation ownership — sources never edited, staging owns the mapping, the strict gate is the tripwire, kit-owned paths never newly staged — and ADR-0014's remedy charter distinguishes staging-side remedies (link mapping, anchor normalization on the staged copy) from content fixes; ADR-0003 gates this change's delta on `valid: true` non-strict; ADR-0020 fronts the Mermaid lint this design must pass; ADR-0006 owns the **maintainer toolchain** the transform lives in.

```mermaid
flowchart LR
    reader["Site readers — HSF evaluators, adopter maintainers"]

    subgraph maintainer["Maintainer side — hep-metadex repository"]
        glossary["glossary/technical.md + glossary/domain.md — four-column term tables, untouched"]
        others["adr/ · openspec/specs/ · openspec/changes/archive/ · CONTRIBUTING.md · CHANGELOG.md — other staged sources, untouched"]
        config["zensical.toml — committed nav stays docs-only; header comment names the transform"]
        wrapper["tools/docs_site.py — staging wrapper: glossary presentation transform, then the two-tier link rewrite"]
        staged[".site-src/ + .site-src.toml — staged glossary pages as alphabetized per-term heading blocks; every other staged page unchanged; derived nav unchanged"]
    end

    subgraph buildEnv["Build environment — CI or maintainer venv"]
        uv["uv sync — locked, zensical stays at the locked pin"]
        builder["zensical build — strict, validates the transformed pages"]
    end

    subgraph github["GitHub"]
        actions["docs.yml — strict build on every pull request and push to main"]
        pages["GitHub Pages — published site: glossary pages with a populated on-page navigation"]
        blob["github.com sources — the flat insertion-ordered tables readers see on the GitHub tier"]
    end

    glossary -->|"parsed, sorted, re-emitted at build time, never edited"| wrapper
    others -->|"staged by the two-tier rule alone"| wrapper
    config --> wrapper
    wrapper --> staged
    uv --> builder
    staged --> builder
    builder --> actions
    actions -->|"push to main only"| pages
    pages -->|"scan alphabetically, jump to any term"| reader
    blob -->|"source-tier readers keep the insertion order"| reader
```

- Boundaries: everything the change touches sits in the staging wrapper and its staged outputs plus the `zensical.toml` header comment; the glossary sources, every other staged source, the committed settings, the CI workflow, and the **workflow scaffolding** adopters copy are untouched.
- Responsibilities: the staging pass keeps its jobs and gains one — presentation transformation of staged glossary pages — composed ahead of the link rewrite it already owns.
- Key relationships: the transform parses source-shaped text (the kit-mandated table format) and the rewrite runs last, so the two-tier contract holds over exactly the text that is written; the nav-title rule and the mirrored-geometry passthrough depend on the H1-first, path-stable shape the transform preserves.
- Assumptions: the diagram follows the project's established convention (one plain-Mermaid container-level flowchart, lightweight C4-inspired, as the 2026-12-04, #83, and #116 designs set); the theme's TOC renders generated H2 blocks the same way it renders the corpus's existing H2s — verified against the built site's TOC behavior, confirmed on the transformed pages by apply-time spot checks.
- Open question: none structural — the pipeline's shape is unchanged and no in-force ADR is revisited; the `adr` stage records the review manifest.

## Goals / Non-Goals

**Goals:**

- Present each staged glossary page as alphabetized, per-term heading entries — every term a linked entry in the page's on-page navigation — with Definition, Use When, and Avoid content preserved from the source row.
- Keep the transform a build-time invariant of the staged copy: `glossary/` sources unedited, the kit-owned glossary skill's mandated table format untouched, no contributor discipline for future terms.
- Resolve the six delegated decisions: composition and input identification, the parse contract, the sort key, duplicate and anchor safety, the term block shape and heading level, and the implementation home.
- Fail loudly — never silently guessing — on malformed rows, missing tables, and colliding terms.
- Keep the strict build green over the transformed pages.

**Non-Goals:**

- Any edit to `glossary/technical.md`, `glossary/domain.md`, any docs source, or any source under the other reference roots beyond this change's own artifacts.
- Sorting or restructuring the GitHub source files; cross-term links from bold term references; merging the two glossaries; fragment-link guarantees on the GitHub tier.
- Touching kit-owned paths, cutting a **kit release**, touching the CI workflow, or bumping the Zensical pin (no new theme capability is used — the panel populates from headings at the default depth).
- Writing a new ADR — ADR-0014/0018's presentation-ownership pattern already covers a staged-copy presentation transform; the `adr` stage records the review manifest.

## Decisions

**D1 — The transform is a pure function composed before the two-tier rewrite, keyed on the glossary root's repository path.** *(Delegated decision, recorded.)*
The staging path gains `transform_glossary_page(text)` — a pure function (Markdown text in, Markdown text out, `DocsSiteError` on contract violations) — applied to a page exactly when its repository path sits under the `glossary/` **in-site root**, before `rewrite_page_links` runs over the transformed text. Input identification is path-based, not content-based: a page is a glossary page because it stages from `glossary/`, the root the kit's glossary skill owns — so a future third glossary file auto-transforms, and a table in an ADR or spec never does. Composition order is transform-then-rewrite, the recorded direction, for three reasons: the parser sees the canonical source format the kit skill mandates rather than rewrite output that varies with `repo_url`; the transform's emitted text keeps the sources' relative, **org-neutral** links, so the rewrite resolves them by the same two tiers from the same page path; and the rewrite running last means its guarantees (two tiers, fragments, fenced blocks) hold over exactly the text written to the staged tree. Alternatives considered: content-based table detection (a four-column table anywhere would transform — silently widening the rule beyond the glossary); transforming after the rewrite (the parser would consume geometry-dependent rewritten text, and the recorded direction says otherwise); a separate staging function duplicating `_stage_markdown_page` (rejected — the shared helper keeps one staging behavior, and the transform slots in ahead of the rewrite it already calls).

**D2 — The parse contract: locate the four-column table span, replace it with term blocks, pass everything else through verbatim.** *(Delegated decision, recorded.)*
The transform finds the page's glossary table — the header row `| Term | Definition | Use When | Avoid |`, its separator row, and the data rows that follow — and replaces that span with the emitted term blocks; every other line of the page passes through unchanged, so the H1 stays first (the nav-title rule and the mirrored-geometry passthrough both depend on it) and any future prose around the table survives in place. A data row must split into exactly four cells; any other cell count is malformed and fails loudly, `DocsSiteError` naming the offending row — which also catches a raw pipe inside a cell (it reads as a fifth cell). A glossary page with no such table fails loudly too: the kit's glossary skill mandates the table format, so a table-less `.md` under `glossary/` is a format violation, and the companion exclusions (`council.md`, `glossary-reference.md`) already keep process scaffolding out of the transform's path. Escaped-pipe support is out of scope: the corpus carries no pipes in cells, and a pipe-bearing cell reads as malformed rather than being silently reinterpreted. Alternatives considered: a whole-page regex (brittle against cell content — links, code spans, and bold markers live in cells); passing table-less glossary pages through silently (rejected — silently guessing is exactly what the issue forbids); escaped-pipe handling (complexity without a corpus need).

**D3 — The sort key: casefold, hyphens to spaces, whitespace collapsed — plain code-point comparison.** *(Delegated decision, recorded.)*
Each term's key is its cell text stripped, casefolded, hyphens mapped to spaces, and whitespace collapsed to single spaces; the emitted blocks sort by plain code-point comparison of the key. The properties fall out: prefix ordering is automatic ("Kit release" sorts before "Kit release gate", the issue's own example); hyphenated terms sort dictionary-style rather than by punctuation code points ("Write-back" orders by "write back", so a reader scanning the W entries sees word order, not a hyphen-driven jump); and the rule is deterministic and locale-free — the **maintainer toolchain** stays stdlib-only with no collation dependency. Alternatives considered: raw casefold without hyphen mapping (rejected — the space/hyphen code-point boundary at "Write-back" vs "Write off" would let punctuation decide word order, and the issue explicitly names hyphen handling as a decision to make, not to skip); Unicode normalization or locale collation (no corpus need; non-deterministic across environments).

**D4 — Duplicate and anchor safety: one normalized key, per page, failing loudly.** *(Delegated decision, recorded.)*
Within one page's parsed table, two terms producing the same D3 key fail loudly, `DocsSiteError` naming both terms. The normalized key subsumes the issue's duplicate-casefolded rule (casefolded-equal terms always share the key) and closes the collision class review surfaced: a future "Self spec" beside the existing "Self-spec" shares the key and fails the build rather than silently sharing a generated anchor. The check's scope is per page — terms on different pages carry disjoint anchor spaces and stage independently, and no term appears in both files today — matching the per-page transform shape. One residual stays open by design: the normalized key does not model the theme's slug algorithm, so an exotic punctuation pair outside the space/hyphen class could still collide; that is accepted (review and the strict build are the backstops) rather than coupling the staging pass to theme internals. Alternatives considered: casefold-only equality (the literal issue rule — rejected as it leaves the known space/hyphen class open); replicating Zensical's slug algorithm (rejected — couples the transform to theme internals for a class the normalized key already covers realistically); a cross-file check (rejected — different pages, disjoint anchors, no failure mode).

**D5 — The term block is confirmed tabular: an H2 heading plus a two-column Field/Content mini-table.** *(Delegated decision, recorded.)*
Each term emits one H2 heading — the recorded direction, now verified: the built site's "On this page" panel lists H2 anchors at the default depth, no configuration needed — whose text is the term cell verbatim, so the anchor derives from the term exactly as a reader expects, followed by a two-column mini-table with Definition, Use When, and Avoid rows carrying the source cells verbatim. The heading level stays H2: it is the top level under the page's H1, and the panel surfaces H3s too, so an adjustment would buy nothing — the recorded direction stands confirmed, not re-weighed. The tabular block stands over prose with bold lead-ins for the same reasons explore mode recorded: a lookup block wants labeled fields, and tables are the corpus's native shape — the sources themselves are tables, so no new rendering territory is invented. Alternatives considered: prose with bold lead-ins (the issue's other option — loses the field structure the recorded direction chose); a single-row three-column table under the H2 (three wide prose columns render poorly at reading widths and bury the field labels in a header row); H3 entries (workable but strictly deeper for no gain).

**D6 — Implementation stays in `tools/docs_site.py` beside its tests, as pure functions.**
The transform, its key, the parser, and the emitter land in the wrapper as pure functions; the glossary branch of the reference staging composes them before the rewrite; the module and function docstrings gain the transform's description. `tools/docs_site_test.py` gains red-first coverage in a new `GlossaryTransformTest` home beside the existing suites: the parse/sort/emit round trip over a table; ordering under the key (the "Kit release" prefix case, casefold, and hyphen-as-space with "Write-back"); loud failure on a malformed row, a missing table, and a duplicate normalized key; composition — the rewrite runs after the transform and resolves a cell's relative link by the two tiers; and staging — a glossary page stages transformed with its source never modified, non-glossary reference pages stage byte-identical to a pass without the transform, and nav titles still derive from the H1. Work follows the project's test-first rules with the senior-dev subagent in small batches.

**D7 — Apply-time verification re-runs the strict build on the transformed pages and spot-checks the built HTML.**
`uv run tools/docs_site.py build` must pass `--strict` over the transformed site — the staged-page count is unchanged, since the transform restructures two existing pages and adds none. The spot checks confirm on `site/`: each glossary page's "On this page" panel lists every term as a linked entry in alphabetical order; the term blocks render their Field/Content tables; the ADR links inside term content resolve to the staged ADR pages (mirrored geometry preserved through the transform); and the non-glossary staged pages are unchanged. `git status` shows zero edits under `glossary/`, `docs/`, and every kit-owned path. `openspec validate stage-glossary-term-entries --type change` reads `valid: true` (non-strict per ADR-0003; the step-detection warnings are its known issue). The Zensical pin does not move — the change uses no capability the locked 0.1.2 does not already have.

## Risks / Trade-offs

- [A future malformed glossary row breaks CI] -> deliberate, and the failure is the issue's own rule: the error names the row, and the remedy is a content fix in the glossary source through the kit skill's mandated format — a normal repository edit, distinct from ADR-0014's staging-side remedy charter, which covers presentation and link remedies on the staged copy, not content-format violations in the source.
- [The 22-entry panel renders as a wall of links] -> the panel is the lookup affordance the issue asks for, and 22 entries is a realistic term-count TOC; the apply-time spot checks view it, and a poor rendering returns the block shape or heading granularity to planning rather than being silently waived.
- [Staged and GitHub presentations diverge] -> accepted by the issue's settle: ordering is site-only, the sources remain the canonical single-edit surface, and the **Kit reminder** stays green because no kit path moves.
- [The transform's generated anchors join the corpus] -> nothing links into glossary pages with fragments today, the terms' anchors are reachable from the page's own navigation, and the strict build validates the pages' links; the normalized-key check (D4) keeps the anchors unique within the realistic collision class.
- [An exotic punctuation pair collides beyond the normalized key's reach] -> accepted residual (D4); the strict build plus review are the backstops, and hardening further would couple the transform to theme slug internals.
- [Zensical renders the Field/Content mini-tables poorly] -> tables are the corpus's native shape and the sources render today; the spot checks confirm, and a poor rendering returns the block shape to planning.

## Migration Plan

Planning artifacts (this change's `openspec/changes/stage-glossary-term-entries/` set, spec delta included) ride the planning PR on the **issue branch** `117-stage-glossary-term-entries`. The implementation PR on the apply branch carries the code zone, never mixed with specs-zone files per the BDD zone rules: `tools/docs_site.py` and `tools/docs_site_test.py` (the transform, its composition, the red-first tests) and the `zensical.toml` header comment (naming the glossary presentation transform — no settings change). No `glossary/` edit rides this change. No data, no APIs, no coordination: merging to `main` lets `docs.yml` build and publish the transformed pages on the next push. Rollback is reverting the implementation merge — the site rebuilds with the flat tables, and because no source was ever touched, there is nothing to restore.

## Open Questions

- None structural. No in-force ADR is revisited: all twenty are Accepted with no Supersedes field; ADR-0014/0018's staging-pass presentation ownership extends to per-page presentation — the same staged-copy ownership the **two-tier link rewrite** already exercises, with sources untouched and the strict gate as tripwire; ADR-0007/0013 (pipeline and theme) stand with no configuration change; ADR-0003 gates the delta non-strict; ADR-0006's toolchain gains no dependency; ADR-0009/0010/0012 (kit channels) are untouched with no **kit release**; ADR-0020's lint passes with zero findings on this design. The `adr` stage records the review manifest.
