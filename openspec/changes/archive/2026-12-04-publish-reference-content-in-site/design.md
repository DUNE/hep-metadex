## Context

The **documentation site** publishes today exactly as ADR-0007 and ADR-0013 delivered it: `tools/docs_site.py` stages the seven `docs/` pages into `.site-src/`, rewrites every `../`-escaping inline link to a GitHub blob URL derived from `repo_url`, derives `.site-src.toml` from the committed `zensical.toml` (changing only `docs_dir`), and drives `zensical build --strict`; CI (`.github/workflows/docs.yml`) gates every pull request and push on that build and deploys to GitHub Pages from `main` only. Everything a reader needs to assess the repository's governance depth — the glossary (2 files), thirteen ADRs, eleven capability specs, and eleven archived changes (99 markdown files: 63 canonical planning artifacts, 36 council/companion files) — lives outside the staged tree, so the 93 docs links into `glossary/` and `adr/` bounce readers to the GitHub file browser. The 2026-11-19 explore-mode spike verified the staging pipeline and the strict build with the reference content staged end to end.

Grounding for what follows, verified against the repository this change was planned in:

- Out-of-tree link inventory: 108 links — 93 into `glossary/` (53) and `adr/` (40), 15 into remaining root artifacts (README, CONTRIBUTING, LICENSE, CHANGELOG, `.github/`, `openspec/config.yaml`, `openspec/schemas/`). Zero of the 93 carry `#anchor` fragments.
- Cross-link surface inside the four reference roots is tiny: `glossary/technical.md` links to `../adr/0005-…` and `../adr/0012-…`; the ADRs, specs, and archived changes carry only external links outside code fences. Links inside Gherkin fences are code text, and the wrapper's fence-skipping logic already excludes them from rewriting.
- Archived planning artifacts start at `##` headings (no H1); ADRs, specs, and glossary files carry H1s. Non-markdown files under the roots are only `.openspec.yaml` stamps and a `.gitkeep`.
- None of `tools/`, `zensical.toml`, `glossary/`, `adr/`, `openspec/specs/`, or `openspec/changes/` is a kit path in `KIT-MANIFEST.yaml`; the single kit-owned staged path, `docs/intent-prompt-guidelines.md`, is already staged today as part of `docs/` and keeps that treatment.

All thirteen ADRs are in force (none supersedes another). ADR-0007 is the live constraint set this design extends — its staging pass owns link rewriting, its strict gate owns validation, its hosting-move property owns the config surface; ADR-0003 governs how the delta spec validates; ADR-0006 owns the **maintainer toolchain** the staging pass lives in; ADR-0013 owns the theme configuration the enlarged site keeps using.

```mermaid
flowchart LR
    reader["HSF evaluators and adopter maintainers"]

    subgraph maintainer["Maintainer side — hep-metadex repository"]
        docs["docs/ — seven Markdown sources, untouched"]
        roots["glossary/ · adr/ · openspec/specs/ · openspec/changes/archive/ — reference sources, untouched"]
        config["zensical.toml — committed nav stays docs-only"]
        wrapper["tools/docs_site.py — staging wrapper: two-tier rewrite, reference staging, derived Reference nav"]
        staged[".site-src/ + .site-src.toml — staged docs pages + reference/ tree + derived config with Reference nav"]
    end

    subgraph buildEnv["Build environment — CI or maintainer venv"]
        uv["uv sync --locked (zensical stays at the locked pin)"]
        builder["zensical build --strict — validates the enlarged site"]
    end

    subgraph github["GitHub"]
        actions["docs.yml — strict build on every PR and push to main"]
        pages["GitHub Pages — published site, ~96 pages"]
        blob["github.com blob URLs — remaining root artifacts"]
    end

    docs --> wrapper
    roots -->|"copied at build time, never edited"| wrapper
    config --> wrapper
    wrapper --> staged
    uv --> builder
    staged --> builder
    builder --> actions
    actions -->|"push to main only"| pages
    pages --> reader
    blob -->|"15 out-of-tree links keep their bounce"| reader
```

- Boundaries: everything the change touches sits in the staging wrapper and its derived outputs; the committed config's nav mechanics, the CI workflow, the docs sources, the reference sources, and the **workflow scaffolding** adopters copy are untouched.
- Responsibilities: the staging pass now owns three jobs — docs-page link rewriting (two-tier), reference-content staging, and Reference-navigation derivation; the strict gate owns validation of the enlarged site; the theme keeps owning all reader-side behavior.
- Key relationships: the four reference roots flow into the build tree as a mirrored `reference/` subtree; the derived config carries both the committed docs nav and the generated Reference section, so the committed `zensical.toml` never lists staged pages.
- Assumptions: the theme's sidebar renders the Reference section's nested entries (three levels under Change Archive) acceptably; apply spot-checks the built HTML and can flatten the nesting if it renders poorly.
- Open question: none structural — the pipeline's shape is unchanged; only the wrapper's staging and config-derivation internals grow.

## Goals / Non-Goals

**Goals:**

- Stage the four reference roots into the build tree as site pages, copying at build time with zero edits, moves, or renames of any source.
- Resolve the 93 glossary/ADR links (and any future link into the four roots) to in-site pages while the 15 remaining out-of-tree links keep their absolute GitHub URLs — the **two-tier link rewrite**.
- Give every staged page a titled navigation entry under a Reference section, with titles in configuration (derived), no front-matter anywhere.
- Keep the strict build green over the enlarged site — zero invalid internal links and anchors, including cross-links among staged content.
- Record the behavior in the `docs-site` delta spec and the decision in successor ADR-0014.

**Non-Goals:**

- Any edit, move, or rename under `glossary/`, `adr/`, or `openspec/` beyond this change's own deliverables (ADR-0014, the two glossary rows, the change's own artifacts).
- New links from docs pages into specs or archives (existing links simply resolve differently); docs-source edits of any kind.
- Touching kit paths or cutting a **kit release**; touching the CI workflow; bumping the Zensical pin (no new theme capability is used).
- Acceptance-runner wiring for the delta's scenarios — that stays with #20, per ADR-0007's follow-up note.

## Decisions

**D1 — Staged URL layout mirrors repository paths under `reference/`.** *(Delegated decision, recorded.)*
Every staged page lands at `reference/<repo-path>`: `reference/glossary/domain.md`, `reference/adr/0007-…md`, `reference/openspec/specs/docs-site/spec.md`, `reference/openspec/changes/archive/<change>/proposal.md`. One uniform rule, no per-root special cases, and the URL is the repo path — an evaluator can map any site page back to its source by deleting the prefix. Critically, mirroring preserves sibling geometry: `glossary/technical.md`'s `../adr/0005-…` link resolves unchanged inside the staged tree, so staged-to-staged relative links need no rewrite at all. Alternatives considered: flattening or pretty-renaming (breaks geometry, needs a per-file rewrite table, and hides the source mapping); per-type subtrees at the staging root (same problem for cross-root links); staging under the real `openspec/` path shape without a prefix (collides with docs pages' flat URLs and muddles the site's own content from copied repository content).

**D2 — Archive depth: the canonical planning artifacts, not every file and not proposal-plus-index.** *(Delegated decision, recorded.)*
Each archived change stages `proposal.md`, `design.md`, `adr.md`, `tasks.md`, and its `specs/**/spec.md` deltas — 63 pages — while `*.council.md` and `*-glossary-reference.md` companions (36 files) and non-markdown files (`.openspec.yaml` stamps) stay unstaged. The canonical set is exactly the governance-depth story the issue's actor comes for: what was proposed, how it was designed, what was decided, what was done, what the spec required. Council notes and glossary references are process scaffolding — they remain readable on GitHub, and the exclusion is one filename rule in the staging pass to revisit if evaluation ever wants them. Proposal-plus-index was rejected because it flattens that story to one page per change; every-artifact was rejected because it publishes process noise and enlarges the navigation and strict-gate surface for no evaluator value.

**D3 — One rewrite rule, applied to docs pages and staged pages alike: a link target resolves in-site if and only if it is a published site page.** *(Delegated decision, recorded.)*
The rewrite resolves each `../`-escaping link's repo-relative target, then: if the target sits under the four in-site roots, the link becomes the staged page's URL (`reference/<repo-path>`); if it sits under `docs/`, it becomes the staged docs page's URL; otherwise it becomes `{repo_url}/blob/main/{path}` exactly as today. For docs pages (staged flat at the staging root) the reference target is a plain relative link like `reference/glossary/technical.md`; for staged pages whose links escape the staged set, the same resolution applies from the staged page's location. Fragments pass through untouched; fenced code blocks are skipped by the existing fence logic. This supersedes ADR-0007's single-tier rule and is what ADR-0014 records. Today zero staged-page links need any rewrite (the two glossary→ADR links survive by geometry, external links pass through), so the staged-page half of the rule is forward-looking robustness, exercised by unit tests.

**D4 — Gherkin fences keep their `gherkin` info strings; highlighting is whatever the theme's highlighter does with them.** *(Delegated decision, recorded.)*
Spec pages and archived artifacts stage verbatim, fences included. `gherkin` is a standard highlight.js language, so the theme is expected to highlight the blocks; if the installed highlighter does not know it, the block renders plainly — content-correct either way, and correctness never depends on highlighting. Rewriting info strings to a "safer" language would lie about the content and diverge the staged copy from its source for a cosmetic gain; stripping them loses semantics. Apply spot-checks one staged spec page's rendered fence.

**D5 — The Reference navigation is derived by the staging pass, not committed.**
The committed `zensical.toml` keeps its docs-only nav untouched; the staging pass appends a generated Reference section to the derived config's `nav`: Glossary, ADRs, Specifications, and Change Archive — the archive subsection grouping each change's canonical artifacts by title (three nesting levels under Change Archive). Titles are deterministic: the page's H1 text where one exists (all glossary pages, ADRs, specs), and artifact-plus-change labels for the H2-starting planning artifacts (for example "Proposal — 2026-11-20-modernize-docs-site-theme"). The derived `.site-src.toml` is configuration — the build reads every title from it — so the spec's titles-in-configuration invariant holds and no source gains front-matter. The alternative, a committed nav listing ~89 staged pages, would re-touch `zensical.toml` on every archive event and drift the moment a change archives without a nav edit; derivation makes the nav self-maintaining, exactly like the staging tree itself.

**D6 — Uneditable-source link failures get staging-side remedies only; the strict gate stays the tripwire.**
The gate will validate staged copies of sources this change is forbidden to edit. Today's corpus is safe — zero anchor fragments ride the 93 rewritten links, and the staged content's only relative links survive by geometry — and GitHub-style and Zensical-style slugs agree on it, which the strict build proves at apply. If drift ever appears (a future glossary row, ADR, or archived change carrying a link or anchor the site cannot resolve), the fix lands in the staging pass — a target mapping or anchor normalization applied to the staged copy — never in the source, and never by scoping staged pages out of the gate (the issue's rule demands the enlarged site pass validation, not evade it). The staging pass owns the target mapping; that charter is exactly ADR-0007's, extended.

**D7 — Implementation lives entirely in `tools/docs_site.py` beside its tests, as pure functions.**
A staged-roots table (the four roots with their `reference/` prefixes and the archive inclusion/exclusion rules), a generalized two-tier resolver behind the existing line rewriter, per-root staging functions reusing the wipe-and-copy staging model, and a nav-derivation function feeding the derived-config emitter. `tools/docs_site_test.py` (the existing regression home) gains cases for: tier selection on all four in-site roots and every remaining-root shape; fragment preservation; fence skipping; archive inclusion/exclusion; nav determinism and title rules. Work follows the project's test-first rules with the senior-dev subagent in small batches.

**D8 — Apply-time verification re-runs the strict build on the enlarged site and spot-checks the built HTML.**
`uv run tools/docs_site.py build` must pass `--strict` over ~96 pages; the spot checks confirm the Reference section renders in the sidebar, one staged ADR page and one spec page (Gherkin fence intact) render correctly, one docs page's glossary link resolves to the staged page (not GitHub), one remaining-root link still resolves to GitHub, and `git diff` shows zero changes outside the change's declared file set. The Zensical pin does not move — the change uses no capability the locked 0.1.2 does not already have.

## Risks / Trade-offs

- [Strict gate validates sources the change cannot edit] -> the gate stays on and failures are visible; remedies are staging-side by charter (D6); today's corpus carries zero anchors and zero escaping links, so the initial risk is latent, not live.
- [Anchor-slug drift between GitHub and Zensical appears in future content] -> the staging pass normalizes fragments on staged copies when it appears; the strict build catches it the moment it exists.
- [Derived-nav titles go stale or ugly (long ADR H1s, label conventions)] -> titles are deterministic and reviewed at apply; the strict build fails on nav targets that do not exist, so drift fails loudly rather than silently.
- [Three-level nesting under Change Archive renders poorly in the sidebar] -> apply spot-checks the built sidebar; the fallback is flattening per-change entries directly under Reference, a one-line change to the nav-derivation function.
- [Site grows from 7 to ~96 pages] -> navigation pruning keeps the sidebar manageable; build cost stays trivial; the growth is the point — governance depth becomes readable in-site.
- [Staging-pass complexity grows] -> the new behavior is pure functions behind unit tests in the existing regression home; the wrapper's public interface (build/serve) is unchanged.

## Migration Plan

Single pull request on the **issue branch**: `tools/docs_site.py` and `tools/docs_site_test.py` (staging, two-tier rewrite, nav derivation, tests), the `zensical.toml` header comment (it gains a line saying the wrapper stages reference content and derives the Reference nav — no settings change), the two new `glossary/technical.md` rows, the new `adr/0014-…md`, and the change's `specs/docs-site/` delta. No data, no APIs, no coordination: merging to `main` lets `docs.yml` build and publish the enlarged site on the next push. Rollback is reverting the merge — the site rebuilds at seven pages, and because no source under the reference roots was ever touched, there is nothing to restore.

## Open Questions

- ADR-0007's out-of-tree rewrite decision (single-tier: every escaping link becomes a GitHub URL) is revisited by D3. Per the design rules this is flagged rather than edited in place: the `adr` artifact records successor ADR-0014, the route already confirmed in planning. No other in-force ADR is revisited — ADR-0003 (fenced Gherkin validation), ADR-0006 (toolchain), ADR-0013 (theme configuration), and the kit ADRs (0009, 0012) all hold unchanged.
- Acceptance-suite wiring for the delta's scenarios remains with #20; until then the strict build plus unit tests carry the enforceable weight, per ADR-0003's known-issue note.
