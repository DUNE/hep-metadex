## Context

The **documentation site** publishes exactly as the #83 change (stage-contributing-in-site) delivered it: `tools/docs_site.py` stages `docs/` plus the four reference roots and the single-file root CONTRIBUTING.md into `.site-src/` (every staged page mirroring its repository path under `reference/`), rewrites every relative inline link by the **two-tier link rewrite**, derives the generated navigation — the Contributing section, then the Reference section with its Glossary, ADRs, Specifications, and Change Archive subsections — and drives `zensical build --strict`; CI gates every pull request and push on that build and deploys to GitHub Pages from `main` only. The release-consumption story still bounces: `docs/usage.md`'s "Watch what changed" bullet links `../CHANGELOG.md`, which the resolver maps to the GitHub tier today, so the kit's release history — the record setup.md's store-layout table and usage.md's release-consumption section both tell readers to watch — is readable on the site only via GitHub's file browser. The proposal settles the staged path (`reference/CHANGELOG.md`), the placement (a direct titled entry inside the Reference section, between the Specifications and Change Archive subsections, no subsection wrapper, no top-level Changelog section, Contributing unchanged), and the zero-kit-paths release posture; this design owns the three delegated decisions — the derivation's table structure for the positioned flat entry, the glossary rows' amend-or-stand resolution, and whether the built-HTML spot checks extend to the mixed nav list and the version-link headings.

Grounding for what follows, verified against the repository this change was planned in:

- `tools/docs_site.py` today: `_IN_SITE_FILES = ("CONTRIBUTING.md",)` feeds three consumers — the staging loop in `main()` (each file staged via `stage_single_file_root` at `reference/<repo-path>` through the shared `_stage_markdown_page`), the tier check in `_resolve_link_target` (`repo_target in _IN_SITE_FILES`, exact match), and `derive_generated_nav`, which loops `_IN_SITE_FILES` and builds one top-level section per file keyed by `_FILE_NAV_SECTION_TITLES = {"CONTRIBUTING.md": "Contributing"}` before appending the Reference section. Adding `CHANGELOG.md` to the tuple alone therefore stages the page and flips the tier but leaves the nav derivation with no title entry for the new file — a loud failure, not a silent wrong section.
- `derive_reference_nav` builds `{"Reference": subsections}` by walking `_REFERENCE_NAV_SECTIONS` in order — glossary → Glossary, adr → ADRs, openspec/specs → Specifications, openspec/changes/archive → Change Archive — each subsection `{"Title": [page entries]}`, each page entry `{title: staged path}` titled by the first-H1 rule. The Reference list is therefore homogeneous today: subsection dicts only.
- CHANGELOG.md's corpus: first heading `# Changelog` (H1 — the existing title rule yields "Changelog" with no new rule); exactly one relative inline link (ADR-0009), which staged at `reference/CHANGELOG.md` resolves by mirrored geometry byte-identically — `adr/0009-...` relative from `reference/` is the staged ADR page — so the staged changelog needs zero rewrites; scheme-absolute links (Keep a Changelog, semver.org); six reference-style release-tag definitions (`[1.0.0]: https://github.com/DUNE/hep-metadex/releases/tag/v1.0.0` through `[1.2.2]`), which the inline-link rewriter never touches because definitions are not inline links; and version headings `## [X.Y.Z] - date` whose bracketed text renders as a link only where a definition matches — the current `## [1.2.3]` heading has no definition and renders as plain text.
- Exactly one in-site link flips: `docs/usage.md`'s "Watch what changed" bullet (`../CHANGELOG.md`). setup.md's and maintainer.md's CHANGELOG.md mentions are code text, not links; no other staged source links the changelog relatively.
- All twenty ADRs are in force (every one Accepted, none carrying a Supersedes field). ADR-0018 owns the root-set parameter — each root addition is an ordinary change carrying its own spec delta and justification, never an ADR revision — and ADR-0014's boundaries hold unchanged: sources never edited, staging owns target mapping, the strict gate stays the tripwire, kit-owned paths never newly staged. ADR-0020 fronts the Mermaid lint this design must pass; ADR-0003 owns delta validation (fenced Gherkin, non-strict).
- `tools/`, `zensical.toml`, `glossary/`, and `openspec/specs/` are repo-local (absent from `KIT-MANIFEST.yaml`); the kit-owned docs paths (`docs/intent-prompt-guidelines.md`, `docs/harnesses/`) are untouched.

```mermaid
flowchart LR
    reader["Site readers — HSF evaluators, adopter maintainers"]

    subgraph maintainer["Maintainer side — hep-metadex repository"]
        docs["docs/ — nine Markdown sources, untouched"]
        roots["glossary/ · adr/ · openspec/specs/ · openspec/changes/archive/ — reference sources, untouched"]
        contributing["CONTRIBUTING.md — repository root, untouched"]
        changelog["CHANGELOG.md — repository root, untouched"]
        config["zensical.toml — committed nav stays docs-only"]
        wrapper["tools/docs_site.py — staging wrapper: two single-file roots, positioned flat Reference entry"]
        staged[".site-src/ + .site-src.toml — staged docs pages + reference/ tree now including reference/CHANGELOG.md + derived config: Contributing section, then a Reference list whose changelog entry sits directly between Specifications and Change Archive"]
    end

    subgraph buildEnv["Build environment — CI or maintainer venv"]
        uv["uv sync --locked (zensical stays at the locked pin)"]
        builder["zensical build --strict — validates the enlarged site"]
    end

    subgraph github["GitHub"]
        actions["docs.yml — strict build on every pull request and push to main"]
        pages["GitHub Pages — published site"]
        blob["github.com blob/tree URLs — README, LICENSE, .github/, .agents/, directory targets; the changelog link leaves this tier"]
    end

    docs --> wrapper
    roots -->|"copied at build time, never edited"| wrapper
    contributing -->|"copied at build time, never edited"| wrapper
    changelog -->|"copied at build time, never edited"| wrapper
    config --> wrapper
    wrapper --> staged
    uv --> builder
    staged --> builder
    builder --> actions
    actions -->|"push to main only"| pages
    pages --> reader
    blob -->|"remaining-root links keep their bounce"| reader
```

- Boundaries: everything the change touches sits in the staging wrapper and its derived outputs plus the two glossary rows; the committed config's settings, the CI workflow, the docs sources, CHANGELOG.md itself, the reference sources, and the **workflow scaffolding** adopters copy are untouched.
- Responsibilities: the staging pass keeps its three jobs and grows two of them — staging (a second single-file **in-site root** beside CONTRIBUTING.md) and navigation derivation (a Reference list that carries one direct page entry beside its subsections); link rewriting needs no new rule at all.
- Key relationships: CHANGELOG.md mirrors its repository path under `reference/` exactly as every staged page does, which is why its one relative link needs no rewrite — the staged geometry already resolves it — and why the changelog bullet's flip is a tuple entry, not a resolver change.
- Assumptions: the diagram follows the project's established convention (one plain-Mermaid container-level flowchart, lightweight C4-inspired, as the 2026-12-04 and #83 designs set); Zensical's sidebar renders a nav list mixing section values and a direct page value — the D4 spot checks verify this on the built HTML, and a poor rendering returns the entry's shape to planning rather than being silently waived.
- Open question: none structural — the pipeline's shape is unchanged and no in-force ADR is revisited; the `adr` stage records the review manifest.

## Goals / Non-Goals

**Goals:**

- Stage CHANGELOG.md as the second single-file **in-site root** at `reference/CHANGELOG.md`, copying at build time with zero edits to the repository source.
- Flip usage.md's existing `../CHANGELOG.md` link to the in-site tier through the file-tier tuple alone — no docs-source edit.
- Derive the Reference section's direct changelog entry — between the Specifications and Change Archive subsections, titled "Changelog" by the existing first-H1 rule, carried in the derived `.site-src.toml` — with no top-level Changelog section and the Contributing section and its position unchanged.
- Resolve the three delegated decisions: the positioned flat entry's table structure, the glossary rows' amend-or-stand resolution and wording, and the spot-check extension.
- Keep the strict build green over the enlarged site.

**Non-Goals:**

- Any edit to CHANGELOG.md, any docs source, or any source under the reference roots beyond this change's own deliverables (the two glossary rows, this change's artifacts).
- Staging any other repository-root artifact (README and LICENSE stay GitHub-tier, each its own future decision per ADR-0018); directory-index page generation.
- Touching kit-owned paths, cutting a **kit release**, touching the CI workflow, or bumping the Zensical pin (no new theme capability is used).
- Writing a new ADR — ADR-0018 anchors the mechanism; per its own text each root addition is an ordinary change, and the `adr` stage records the review manifest.

## Decisions

**D1 — CHANGELOG.md joins `_IN_SITE_FILES`; staging and tier mechanics need no new rule.** *(Delegated decision, recorded.)*
The tuple entry is the whole staging and resolution story: `main()`'s existing loop stages the file through `stage_single_file_root` at `reference/CHANGELOG.md` (`_staged_page_path` mirrors the repository path under `reference/`), and the exact-match check `repo_target in _IN_SITE_FILES` flips usage.md's `../CHANGELOG.md` to the staged page — look-alikes such as `CHANGELOG.md.bak` cannot match a file entry's exact-match semantics, the property #83 built when it split directory prefix-match from file exact-match. A missing source stages nothing, mirroring the missing-root behavior the fake-tree tests rely on. Alternatives considered: a changelog-specific staging path (duplicates the shared page-staging helper for no difference); prefix-matching file entries (re-introduces exactly the look-alike hazard the exact-match semantics exist to prevent); staging the changelog under `docs/` at build time (moves content GitHub surfaces at the repository root, and breaks the mirror mapping that gives the staged page its zero-rewrite geometry).

**D2 — The nav derivation gains a positioned flat-entry table; top-level sections derive from the section-title table only.** *(Delegated decision, recorded.)*
The Reference list becomes heterogeneous — subsection dicts plus one direct page entry — and the tables stay declarative. Two changes: (1) `derive_generated_nav` stops looping `_IN_SITE_FILES` for its top-level sections and loops the keys of `_FILE_NAV_SECTION_TITLES` instead, so a single-file root earns a top-level section exactly when the derivation table titles one — CONTRIBUTING.md keeps its Contributing section, CHANGELOG.md gets none, and a tuple entry without a title entry can no longer KeyError. (2) A new table beside the existing ones — `_REFERENCE_FLAT_FILES`, a dict mapping a single-file root's repository path to the `_REFERENCE_NAV_SECTIONS` repo-prefix its entry follows, `{"CHANGELOG.md": "openspec/specs"}` — drives `derive_reference_nav`: while building the subsection list in table order, the derivation emits each flat file's entry (via the existing `_reference_page_entry`, first-H1 title rule and all) immediately after the anchor subsection's position, whether or not that subsection staged, so the position is deterministic in every partial tree; multiple flat files on one anchor sort by repository path. Anchoring on the preceding sibling (Specifications) rather than the following one (Change Archive) reads naturally — the release record follows the specifications — and keeps the entry's position stable if a future change moves the archive subsection; the spec's scenario names both neighbors, and the unit tests pin today's order. A flat file whose page did not stage emits nothing, preserving the derivation's omit-when-empty behavior. Alternatives considered: restructuring `_REFERENCE_NAV_SECTIONS` into a unified ordered table carrying both shapes (more invasive to the four existing subsection entries for one new entry); emitting the flat entry by index arithmetic at the call site (moves the placement rule out of configuration into code); giving the changelog a one-entry subsection wrapper (rejected in planning — the settled shape is a direct entry, no wrapper).

**D3 — Both glossary rows are amended, minimally.** *(Delegated decision, recorded.)*
The issue's delegated decision — amend the **reference content** row or record why it stands — resolves as amend, because the row's definition ("...copies into the **documentation site** as in-site pages under a Reference navigation section") turns actively misleading the moment a non-reference-content root sits under the Reference navigation section: a reader would conclude everything in that nav section is reference content. The amendment decouples the term from navigation: the definition drops "under a Reference navigation section" and reads as the source-root fact it always was — the glossary, ADR, capability-spec, and archived-change content staged from the four directory roots. The **in-site root** row — proposal-flagged as a companion candidate — updates its example wording in the same stroke: "a single file such as CONTRIBUTING.md" becomes the plural "single files such as CONTRIBUTING.md and CHANGELOG.md", keeping the row's exemplary phrasing accurate for the second single-file root. Both edits are wording-only; no term is renamed, no new term is needed, and per ADR-0018's follow-up note this change's artifacts record the rationale. Alternatives considered: recording why the **reference content** row stands (rejected — a one-line decoupling is cheaper than maintaining a known imprecision against a shipped counterexample); defining a new term for the Reference-section pages (multiplies terms for no new concept — the section already mixes staged roots by design now).

**D4 — The built-HTML spot checks extend to the mixed nav list and the version-link headings.** *(Delegated decision, recorded.)*
Both extensions are new rendering territory for the locked Zensical: the sidebar has never rendered a nav list mixing section values with a direct page value, and the site has never rendered reference-style links inside headings. The apply-time spot checks therefore add: the Reference section's sidebar entry for the changelog renders as a direct entry between Specifications and Change Archive (not nested, not a section); a version heading that has a definition (for example the `[1.2.2]` heading) navigates to its GitHub release tag; and the `[1.2.3]` heading renders as plain text — recorded as the source's current state, not a regression, since CHANGELOG.md content is out of scope. If the mixed list renders poorly, the flat-entry shape returns to planning — the settled rule is not silently waivable at apply time. Alternatives considered: keeping the spot checks at #83's scope (rejected — the two renders are exactly what this change adds to the site, and the strict build validates links, not sidebar shape); promoting the checks to automated tests (out of proportion — they assert a theme's rendering, not the staging pass's contracts, and the unit tests already pin the derived nav structure).

**D5 — Implementation stays entirely in `tools/docs_site.py` beside its tests, as pure functions.**
The tuple entry (D1), the two nav-derivation changes (D2), and docstring updates land in the wrapper; no signature changes, `main()`'s summary line keeps its shape (the staged changelog page counts with the reference pages, exactly as the Contributing page does today). `tools/docs_site_test.py` gains red-first cases in the existing homes: `StageSingleFileRootTest` — staging CHANGELOG.md lands at `reference/CHANGELOG.md` with the repository source never modified; the tier tests — a docs page's `../CHANGELOG.md` resolves to the staged page, and a look-alike `CHANGELOG.md.bak` resolves to the GitHub tier; `DeriveReferenceNavTest` — the Reference list carries the flat entry directly between the Specifications and Change Archive subsections, titled from the staged page's H1, anchored after Specifications even when that subsection's pages are absent, and omitted when the changelog page does not stage; `DeriveGeneratedNavTest` — no top-level Changelog section exists, and the Contributing section stays first and unchanged. Work follows the project's test-first rules with the senior-dev subagent in small batches.

**D6 — Apply-time verification re-runs the strict build on the enlarged site and spot-checks the built HTML.**
`uv run tools/docs_site.py build` must pass `--strict` over the enlarged site (the build prints its staged-page count, growing by exactly one changelog page). The spot checks confirm: the sidebar presents the changelog as a direct entry inside the Reference section, between Specifications and Change Archive, with the Contributing section unchanged before it and no top-level Changelog section; the usage page's "Watch what changed" bullet resolves to the staged changelog page, not GitHub; on the staged page, the ADR-0009 link resolves to the staged ADR page and the scheme-absolute links pass through; the D4 checks on the version headings; `git diff` shows zero changes outside the change's declared file set; and the repository's CHANGELOG.md is byte-identical. The Zensical pin does not move — the change uses no capability the locked 0.1.2 does not already have.

## Risks / Trade-offs

- [Zensical renders a mixed nav list poorly or rejects it] -> the strict build fails loudly on an invalid derived nav before anything publishes, and the D4 sidebar spot check catches shape issues the build cannot; a poor rendering returns the flat-entry shape to planning rather than being waived, and the one-entry subsection wrapper remains the known fallback shape a replanning would consider.
- [The strict gate validates a staged copy of a file this change cannot edit] -> the D6-charter of the 2026-12-04 change carries over: a future CHANGELOG.md edit that breaks a link or anchor gets a staging-side remedy (target mapping or anchor normalization on the staged copy), never a source edit and never gate scoping.
- [The positional anchor diverges if the subsection list ever changes] -> D2 anchors the flat entry on the Specifications sibling, so the entry's position is a table fact, not an index; the spec scenario names both neighbors and the unit tests pin the order, so any future divergence is a visible spec decision, not a silent drift.
- [The `## [1.2.3]` heading's missing definition could be mistaken for a rendering regression] -> the D4 spot check records it as the source's current state; CHANGELOG.md content is out of scope, and the gap rides until a kit-release change touches the file.
- [Every future **kit release** appends a changelog section whose headings and anchors join the validated corpus] -> accepted: the gate is the tripwire, failures are visible, and remedies stay staging-side; the growth is the point — the release record stays readable and validated in-site.
- [The glossary amendments touch a row another change might be editing] -> both edits are wording-only, single-line, and ride the implementation PR with the change's other code-zone work; the archive-time spec sync is the reconciliation point.

## Migration Plan

Planning artifacts (this change's `openspec/changes/stage-changelog-in-site/` set, spec delta included) ride the planning PR on the **issue branch** `116-stage-changelog-in-site`. The implementation PR on the apply branch carries the code zone, never mixed with specs-zone files per the BDD zone rules: `tools/docs_site.py` and `tools/docs_site_test.py` (the tuple entry, the nav-derivation changes, the red-first tests), the `zensical.toml` header comment (naming the second staged single-file root and its Reference placement — no settings change), and the two `glossary/technical.md` row amendments (D3). No data, no APIs, no coordination: merging to `main` lets `docs.yml` build and publish the enlarged site on the next push. Rollback is reverting the implementation merge — the site rebuilds without the staged page, and because no source was ever touched, there is nothing to restore.

## Open Questions

- None structural. No in-force ADR is revisited: all twenty are Accepted with no Supersedes field; ADR-0018 anchors this change as an ordinary root addition against the parameter, ADR-0014's boundaries hold unchanged for the second single-file root, and ADR-0007/0013 (pipeline and theme), ADR-0003 (delta validation), ADR-0006 (**maintainer toolchain**), ADR-0009/0010/0012 (kit channels this change does not touch), and ADR-0020 (the Mermaid lint this design passes) all stand. The `adr` stage records the review manifest.
