## Context

The **documentation site** publishes exactly as the 2026-12-04 change delivered it: `tools/docs_site.py` stages `docs/` plus the four reference roots into `.site-src/` (reference pages mirroring repository paths under `reference/`), rewrites every `../`-escaping inline link by the **two-tier link rewrite**, derives a Reference navigation section appended after the committed docs nav in `.site-src.toml`, and drives `zensical build --strict`; CI gates every pull request and push on that build and deploys to GitHub Pages from `main` only. The landing page's "Contributing a change" bullet links `../CONTRIBUTING.md`, which the resolver maps to the GitHub tier today, so the contribution policy — the piece of the HSF-cited user's guide this change can pull in-site with no docs-source edit — bounces readers to the GitHub file browser. The proposal settles the staged path (`reference/CONTRIBUTING.md`), the navigation placement (a generated Contributing section before Reference), the glossary term (**in-site root**), and the generalization direction; this design owns the mechanics.

Grounding for what follows, verified against the repository this change was planned in:

- `tools/docs_site.py` today: `_IN_SITE_ROOTS` holds the four directory roots and feeds both the staging driver (`stage_reference_content` walks each root's directory tree) and the tier check (`repo_target.startswith(_IN_SITE_ROOTS)`); the line rewriter's matcher `_OUT_OF_TREE_LINK` matches only `../`-escaping inline link targets; `_staged_page_path` already yields `reference/CONTRIBUTING.md` for the repo-path `CONTRIBUTING.md`; `_resolve_relative_target` clamps `..` segments at the repository root, so root-level pages resolve cleanly; `derive_reference_nav` returns a single `{"Reference": [...]}` section that `derive_config_text` appends after the committed nav.
- CONTRIBUTING.md's inline-link inventory outside its one fenced code block: 18 links — 9 into `glossary/` (7) and `adr/` (2) that the staged mirror geometry already resolves pass-through-identical from `reference/`; 6 into `docs/` (`usage.md` ×3 with fragments, `intent-prompt-guidelines.md` with a fragment, `governance.md`, `maintainer.md`) that need `../`-prefixed rewrites to the staged docs pages; 2 into `.github/` and `.agents/` that need GitHub URLs; and 1 — `[adr/](adr/)` — whose target is a directory, not a page.
- Every non-`../` relative link in `docs/` is docs-internal and resolves by staged geometry, so widening the matcher cannot change any existing docs page's output — verified by grep across `docs/`.
- All seventeen ADRs are in force (every one Accepted, none carrying a Supersedes field). ADR-0014 owns the two-tier decision and its boundaries — sources never edited, staging owns target mapping, the strict gate stays the tripwire, kit-owned paths never newly staged; ADR-0007 owns the pipeline's shape; ADR-0003 owns delta validation; ADR-0006 owns the **maintainer toolchain**; ADR-0013 owns the theme; ADR-0009/0010/0012 own the kit channels this change does not touch; ADR-0017 owns the project-name prose.
- `tools/`, `zensical.toml`, and `CONTRIBUTING.md` are repo-local (absent from `KIT-MANIFEST.yaml`); the kit-owned docs paths (`docs/intent-prompt-guidelines.md`, `docs/harnesses/`) are untouched.

```mermaid
flowchart LR
    reader["Site readers — HSF evaluators, adopter maintainers, prospective contributors"]

    subgraph maintainer["Maintainer side — hep-metadex repository"]
        docs["docs/ — eight Markdown sources, untouched"]
        roots["glossary/ · adr/ · openspec/specs/ · openspec/changes/archive/ — reference sources, untouched"]
        contributing["CONTRIBUTING.md — repository root, untouched"]
        config["zensical.toml — committed nav stays docs-only"]
        wrapper["tools/docs_site.py — staging wrapper: single-file root staging, generalized two-tier rewrite, ordered generated nav"]
        staged[".site-src/ + .site-src.toml — staged docs pages + reference/ tree (now including reference/CONTRIBUTING.md) + derived config with Contributing and Reference sections"]
    end

    subgraph buildEnv["Build environment — CI or maintainer venv"]
        uv["uv sync --locked (zensical stays at the locked pin)"]
        builder["zensical build --strict — validates the enlarged site"]
    end

    subgraph github["GitHub"]
        actions["docs.yml — strict build on every PR and push to main"]
        pages["GitHub Pages — published site"]
        blob["github.com blob/tree URLs — .github/ and .agents/ targets, the adr/ directory target, README/LICENSE/CHANGELOG"]
    end

    docs --> wrapper
    roots -->|"copied at build time, never edited"| wrapper
    contributing -->|"copied at build time, never edited"| wrapper
    config --> wrapper
    wrapper --> staged
    uv --> builder
    staged --> builder
    builder --> actions
    actions -->|"push to main only"| pages
    pages --> reader
    blob -->|".github/, .agents/, directory, and remaining-root links keep their bounce"| reader
```

- Boundaries: everything the change touches sits in the staging wrapper and its derived outputs; the committed config's settings, the CI workflow, the docs sources, CONTRIBUTING.md, the reference sources, and the **workflow scaffolding** adopters copy are untouched.
- Responsibilities: the staging pass keeps its three jobs and grows each — staging (a single-file **in-site root** beside the four directory roots), rewriting (one generalized rule covering root-relative links), and navigation derivation (an ordered list of generated sections: Contributing, then Reference).
- Key relationships: CONTRIBUTING.md mirrors its repository path under `reference/` exactly as the four roots do, which is why 9 of its 18 links need no rewrite at all — the staged geometry already resolves them.
- Assumptions: the diagram follows the project's established convention (one plain-Mermaid container-level flowchart, lightweight C4-inspired, as the 2026-12-04 change set); the theme's sidebar renders a one-page Contributing section acceptably — apply spot-checks and can adjust the entry's label rule if it renders poorly.
- Open question: none structural — the pipeline's shape is unchanged; ADR-0014's treatment is the `adr` stage's ruling, flagged under Open Questions below.

## Goals / Non-Goals

**Goals:**

- Stage CONTRIBUTING.md as a single-file **in-site root** at `reference/CONTRIBUTING.md`, copying at build time with zero edits to the repository source.
- Flip the landing page's existing `../CONTRIBUTING.md` link to the in-site tier through the staged-roots table alone — no docs-source edit.
- Resolve the staged page's 18 links by the existing two tiers: 9 pass through by staged geometry, 6 docs-tier rewrites, 2 GitHub-tier rewrites, 1 directory-target GitHub-tier rewrite; fragments preserved, the fenced code block untouched.
- Derive a Contributing section before the Reference section in `.site-src.toml`, titled per the existing H1 rule, so the staged page is reachable through a titled navigation entry with its title in configuration.
- Promote the behavior-preserving pass-through to a test-covered invariant while widening the matcher.
- Keep the strict build green over the enlarged site.

**Non-Goals:**

- Any edit to CONTRIBUTING.md, any docs source, or any source under the four reference roots beyond this change's own deliverables (the **in-site root** glossary row, the `adr` stage's ruling, this change's artifacts).
- Staging any other repository-root artifact (README, LICENSE, CHANGELOG stay GitHub-tier); directory-index page generation for targets like `adr/`.
- Touching kit-owned paths, cutting a **kit release**, touching the CI workflow, or bumping the Zensical pin (no new theme capability is used).
- Deciding ADR-0014's treatment here — that ruling is the `adr` stage's deliverable.

## Decisions

**D1 — The staged path follows the mirror rule; the staged-roots table gains a file entry with exact-match semantics.** *(Delegated decision, recorded.)*
CONTRIBUTING.md stages at `reference/CONTRIBUTING.md` — `_staged_page_path` already yields it, and the mirror rule's source-mapping property (delete the `reference/` prefix to find the source) holds for a root file exactly as for the four roots. The staged-roots table becomes two shapes: directory entries keep their trailing slash and prefix-match (`repo_target.startswith(...)`), while a file entry matches its exact repository path — `startswith` on a bare filename would also swallow look-alike paths. Staging gains a single-file path alongside the directory walk: the source is one Markdown file, so the function checks file existence, stages via the shared `_stage_markdown_page` (which owns copy-and-rewrite), and a missing file stages nothing, mirroring the missing-root behavior. Alternatives considered: staging at the staging root's top level (collides with the docs pages' flat namespace and breaks the mirror mapping); a dedicated `contributing/` prefix (a per-root special case with no payoff); reusing `stage_reference_root`'s directory walk against a file path (it checks `is_dir()` and would silently stage nothing).

**D2 — One resolver rule for every staged page: the matcher widens from `../`-escaping links to all relative inline links.** *(Delegated decision, recorded.)*
The matcher matches any inline link target; a guard skips non-relative targets — scheme-absolute URLs, `mailto:`, pure `#fragment` links, and `/root-absolute` paths — and the existing resolution applies unchanged: resolve against the page's repository path, map by tier, and pass through byte-identical when the staged geometry already resolves the target (`relative == target`). That pass-through is what makes the widening behavior-preserving: a docs page's in-tree links (`setup.md`, `harnesses/opencode.md`) and a staged page's geometry-preserving links (CONTRIBUTING.md's 9 glossary/adr links) all resolve to `relative == target` and pass through untouched, so the only observable changes are links that were broken-or-bouncing before. The 2026-12-04 design built the staged-page half of this rule as forward-looking robustness; this is that rule's first real corpus. Alternatives considered: a second matcher special-cased to root-file pages (two rules where one suffices, and the `../` distinction is an artifact of where a page sits, not of the rule); filesystem-backed existence checks in the resolver (breaks the pure-function shape the tests rely on, and the directory rule below covers the real corpus without it).

**D3 — Directory targets resolve to the GitHub tier by the trailing-slash rule.** *(Delegated decision, recorded.)*
A relative target ending in `/` — `adr/`, the one directory target in the corpus — is a directory, not a page: the site stages no directory index pages, so an in-site mapping would point at nothing and fail the strict gate, while GitHub renders directory listings. The resolver maps trailing-slash targets to the GitHub tier (`{repo_url}/blob/main/adr/` — GitHub redirects `blob` to `tree` for directories, or the rule can emit `tree` directly; apply picks the form that renders correctly and the test pins it). A directory-linked-without-slash target would resolve by tier to a nonexistent staged page and fail the strict gate loudly — the D6-charter tripwire, not a silent break. Alternatives considered: generating an index page per linked directory (page-generation machinery for content the source does not contain, and a nav-entry question with no answer); leaving directory links unrewritten (resolves inside `reference/` to a missing path — a guaranteed strict failure).

**D4 — The nav derivation returns an ordered list of generated sections: Contributing, then Reference.** *(Delegated decision, recorded.)*
`derive_reference_nav`'s single-section return shape grows: the derivation produces the generated sections in order — Contributing first, Reference second — and `derive_config_text` appends the list after the committed nav, so the sidebar reads Home, Getting Started, Agent Harnesses, Governance, Maintainers, Contributing, Reference. The Contributing section's title lives in the derivation table beside `_REFERENCE_NAV_SECTIONS` (the same configuration-carries-titles pattern), and the page entry's title follows the existing H1 rule — CONTRIBUTING.md's H1 is "Contributing", so section and entry read the same; that redundancy is accepted to keep the deterministic title rule unbroken, with apply spot-checking the rendered sidebar and a table-sourced entry label as the fallback if it renders poorly. When neither section has pages, nothing is appended, preserving the derivation's None behavior. Alternatives considered: committing the section to `zensical.toml` (breaks the derived-nav invariant — the committed nav would list a page the committed `docs_dir` cannot see, and it would drift the moment staging changes); nesting the page under Reference (rejected in planning — contribution guidance is not **reference content**); appending Contributing after Reference (rejected in planning — it reads as audience-facing guidance, closing the committed sections before the depth material starts).

**D5 — Implementation stays entirely in `tools/docs_site.py` beside its tests, as pure functions.** *(Delegated decision, recorded.)*
The staged-roots table splits into directory and file entries; a single-file staging function reuses the wipe-and-copy model's shared page-staging helper; the matcher widens with its guard; the nav derivation returns the ordered sections; `main()` wires the file root beside the four directory roots and the summary line's shape is unchanged (the staged Contributing page counts with the reference pages). `tools/docs_site_test.py` gains cases for: exact-match tier selection on the file root (and that look-alike paths do not match); the landing-page flip (`../CONTRIBUTING.md` from a docs page resolving to the staged page); root-relative resolution from a root-file page — glossary/adr pass-through by geometry, docs-tier rewrites with fragments, `.github/`/`.agents/` GitHub-tier rewrites; the trailing-slash directory rule; the guard (absolute URLs, fragments, root-absolute paths untouched); the behavior-preserving pass-through over the existing docs-link shapes (the invariant promoted from assumption to test); single-file staging with the source unedited; and the nav order — Contributing before Reference, after the committed sections, titles from the derivation. Work follows the project's test-first rules with the senior-dev subagent in small batches.

**D6 — Apply-time verification re-runs the strict build on the enlarged site and spot-checks the built HTML.**
`uv run tools/docs_site.py build` must pass `--strict` over the enlarged site (the build prints its staged-page count). The spot checks confirm: the sidebar presents the Contributing section between Maintainers and Reference; the landing page's Contributing bullet resolves to the staged page, not GitHub; on the staged page, one glossary link resolves to the staged glossary page, one `docs/` link resolves to the staged docs page, the `.github/` and `.agents/` links resolve to GitHub, and the `adr/` directory link resolves to GitHub; the fenced code block renders untouched; `git diff` shows zero changes outside the change's declared file set; and the repository's CONTRIBUTING.md is byte-identical. The Zensical pin does not move — the change uses no capability the locked 0.1.2 does not already have.

## Risks / Trade-offs

- [The widened matcher changes what the rewriter sees on every page] -> the pass-through identity is the invariant, and D5 promotes it to test coverage over the existing docs-link shapes; the strict build over the full corpus is the backstop.
- [The strict gate validates a staged copy of a file this change cannot edit] -> the D6-charter of the 2026-12-04 change carries over: a future CONTRIBUTING.md edit that breaks a link or anchor gets a staging-side remedy (target mapping or anchor normalization on the staged copy), never a source edit and never gate scoping.
- [Directory links without a trailing slash would silently tier-map to a missing staged page] -> the strict gate fails loudly the moment one exists; the trailing-slash rule covers today's corpus, and the failure mode is visible, not silent.
- [Section-title/entry-title redundancy ("Contributing" over "Contributing") renders awkwardly] -> apply spot-checks the built sidebar; the fallback is a table-sourced entry label, a one-line change to the derivation.
- [Root-file staging is a new shape beside the directory walk] -> it is one function reusing the shared page-staging helper, behind the same unit-test home; the wrapper's public interface (build/serve) is unchanged.
- [The site grows by one page and the nav by one section] -> navigation pruning keeps the sidebar manageable; the growth is the point — the contribution policy becomes readable in-site.

## Migration Plan

Single pull request on the **issue branch** `83-stage-contributing-in-site`: `tools/docs_site.py` and `tools/docs_site_test.py` (single-file root, generalized matcher, directory rule, ordered generated nav, tests), the `zensical.toml` header comment (it gains the fifth root beside the four — no settings change), the new **in-site root** row in `glossary/technical.md`, the `adr` stage's ruling in whatever form it takes, and the change's `specs/docs-site/` delta. No data, no APIs, no coordination: merging to `main` lets `docs.yml` build and publish the enlarged site on the next push. Rollback is reverting the merge — the site rebuilds without the staged page, and because no source was ever touched, there is nothing to restore.

## Open Questions

- ADR-0014's treatment is the `adr` stage's ruling, per the issue's two named forms: a successor/extension ADR recording the fifth root, or a recorded decision that the root set is a parameter of the existing two-tier decision. This design is coherent with either — the staged-roots table is already a parameter of the implementation, and ADR-0014's boundaries (staging owns mapping, sources never edited, strict gate as tripwire, kit paths untouched) hold identically for a single-file root. Per the design rules this is flagged here rather than decided: the `adr` artifact records the ruling.
- No other in-force ADR is revisited — ADR-0007 (pipeline shape), ADR-0003 (delta validation), ADR-0006 (**maintainer toolchain**), ADR-0013 (theme), and the kit ADRs (0009, 0010, 0012) all hold unchanged.
