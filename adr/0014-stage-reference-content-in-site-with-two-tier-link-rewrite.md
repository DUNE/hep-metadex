# ADR-0014: Stage reference content in-site with a two-tier out-of-tree link rewrite

## Status

Accepted

## Date

2026-11-28

## Context and Problem Statement

The **documentation site** ADR-0007 delivered publishes seven pages while the repository's governance depth — the glossary, the ADRs, the capability specs, the archived changes — lives off-site: the staging pass rewrites every out-of-tree link from docs pages (108 at this change's planning, 93 of them into `glossary/` and `adr/`) to GitHub blob URLs, so HSF evaluators and adopter maintainers assessing the repository's governance depth bounce between the site and the GitHub file browser. ADR-0007 explicitly deferred this ("glossary/ADR in-site inclusion remains the candidate follow-up change"), and its boundaries stand: docs sources never change for the site's sake and keep their relative, **org-neutral** links; source files under `glossary/`, `adr/`, and `openspec/` are never moved, renamed, or edited — staging copies at build time; the site tooling stays repo-local outside the **workflow scaffolding** (kit-owned paths are read, never rewritten or newly staged); a hosting move remains a `zensical.toml`-facts-only infrastructure event; and the strict build gates the site on zero invalid internal links and anchors. The 2026-11-19 explore-mode spike verified the staging pipeline and the strict build with the reference content staged, and #47 landed the sectioned navigation a Reference section designs into.

## Considered Options

- Extend the staging pass to stage the four reference roots (`glossary/`, `adr/`, `openspec/specs/`, `openspec/changes/archive/`) in-site and resolve out-of-tree links two-tier: in-site-root targets resolve to staged site pages, remaining root artifacts resolve as absolute GitHub URLs
- Keep all reference content off-site (status quo: every out-of-tree link resolves as a GitHub blob URL)
- Bring reference content in-site by editing docs sources to in-site URLs or moving reference sources under `docs/`

## Decision Outcome

Chosen option: "stage the four reference roots in-site with a **two-tier link rewrite**", because 86% of out-of-tree link traffic targets content that becomes site pages, and evaluators must read the repository's **reference content** — decisions, specifications, change history — without leaving the published site; sources stay untouched because staging copies at build time, docs sources keep their relative links because the staging pass owns the target mapping, and a hosting move still edits only `zensical.toml` facts. This revises ADR-0007's decision in one place — its single-tier rewrite rule ("every out-of-tree link becomes an absolute GitHub URL") is replaced by the two-tier rule — while every other ADR-0007 boundary (staging-pass ownership of rewriting, the strict gate, the hosting-move property, repo-local tooling outside the kit) is extended, not superseded, following the revision pattern ADR-0007 itself set with ADR-0002 and ADR-0013 set with ADR-0007.

### Consequences

- Good, because HSF evaluators and adopter maintainers read the glossary, decision records, specifications, and change history as site pages under a Reference section, and the strict build guarantees zero invalid internal links and anchors across the enlarged site — cross-links among staged ADRs, specs, and glossary entries included.
- Good, because nothing moves: sources under the four roots keep their repository paths and content verbatim, docs sources keep their relative links, and kit-owned paths such as `openspec/schemas/` are never modified or newly staged.
- Bad, because the **maintainer toolchain**'s staging pass grows: it now owns reference staging, the two-tier resolution, and the Reference-navigation derivation — more machinery to keep working as the archive and specs grow, guarded by unit tests and the strict gate.
- Bad, because the strict gate now validates staged copies of sources the repository forbids editing — a future ADR, glossary row, or archived change carrying a failing link or anchor (including GitHub-vs-Zensical anchor-slug drift) breaks CI with no source-side remedy; the remedy charter is staging-side (target mapping or anchor normalization applied to the staged copy), never a source edit and never gate scoping.
- Follow-up: acceptance-suite wiring for the `docs-site` delta's scenarios stays with #20; the archive-depth and URL-layout details are tactical and live in the change's `design.md`.
