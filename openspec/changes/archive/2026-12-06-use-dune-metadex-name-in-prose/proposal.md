## Why

This repository's prose names its first adopter — the worked example every onboarding document cites — only by the repo slug `dune-metadex`, so the project's name, DUNE Metadex, appears nowhere in this repository's markdown (verified: zero matches on 2026-12-06), and the readers this repository most needs to serve — HSF evaluators and adopter maintainers reading the README, the **documentation site**, and its reference mirror, and prospective adopters evaluating the worked example the quick start cites — meet an identifier standing in for a brand on every page that names it. Issue #61 and ADR-0017 settled the brand-versus-identifier policy for this repository's own name; the same policy extends to how this repository's prose names the projects it references.

## What Changes

- **Display prose renames to "DUNE Metadex" — 11 lines, 12 occurrences here, plus the one spec requirement body below (12 lines, 13 occurrences total).** Every occurrence of `dune-metadex` in non-archived markdown that is narrative prose or link display text reads "DUNE Metadex": `README.md` (2 lines, link display text), `docs/index.md` (1), `docs/hsf-affiliation.md` (1, bold link display text), `docs/setup.md` (3 — two link display texts and one narrative sentence), `glossary/domain.md` (1 line, 2 occurrences — the **experiment repository** term's example link and its guidance list), `adr/0001` (1, the Follow-up line), and `adr/0005` (2, the hosting sentences).
- **Identifiers keep the slug byte-for-byte — 16 lines, 16 occurrences.** The two `docs/setup.md` PR-link URLs and the fourteen Given/When/Then machine-identity steps naming the checkout, directory, or working tree — `adopter-onboarding` ×2, `experiment-references` ×9, `store-identity` ×3 — remain `dune-metadex` unchanged, as do repo paths such as `dune-metadex/openspec/changes`.
- **One spec delta.** Of the fifteen slug-bearing lines in `openspec/specs/`, exactly one is prose — `adopter-onboarding`'s *Quick start from a fresh repository* requirement body ("the worked example, dune-metadex, has verified it" becomes "the worked example, DUNE Metadex, has verified it") — so the change carries a single delta spec. The other fourteen are scenario identity steps that keep, under the same adjudication as the archived change `2026-12-06-use-hep-metadex-name-in-prose` (#61): rename display prose; keep URLs, repo paths, and machine-identity steps.
- **The glossary's example list renders mixed.** `glossary/domain.md`'s guidance column reads "like DUNE Metadex, eic-metadex, or sphenix-metadex" — the named adopter renders its name while the prospective adopters keep their slugs, because a name exists for one and not the others.
- **No new ADR.** ADR-0017's policy — prose renders names, identifiers keep slugs — covers how this repository's prose names referenced projects, not only its own name; the change's ADR review records that applicability with no new record in `adr/`. The renamed ADR lines (`adr/0001`'s Follow-up, `adr/0005`'s hosting and dogfood sentences) leave each record's Status, Date, considered options, decision outcome, and consequences unchanged apart from the brand rendering.
- **No kit activity.** No kit-owned file mentions the adopter — not `docs/intent-prompt-guidelines.md`, not the **bootstrap command**, not the schemas — so the change bumps no **kit version file**, adds no changelog entry, and produces no **kit release** (ADR-0009); there is no **kit release gate** wait at archive, unlike #61's v1.2.2.
- **Markdown only, boundary held.** Every occurrence is markdown prose, link text, or a URL — zero tracked non-markdown files contain the slug — so no site chrome, config, or tooling moves, and the **documentation site** mirrors the renamed files reader-visibly as **reference content** (ADR-0014) with no build-side change. The change covers this repository's references to the adopter only: the DUNE/dune-metadex repository's own slug-versus-name question belongs in its own tracker as its own change, and `openspec/changes/archive/**` plus generated site output (`site/`, `.site-src/`) are untouched.

No breaking changes: every edit is presentational prose; no URL, path, identifier, or machine-readable step changes. The arithmetic closes: 12 rename lines + 16 keep lines = 28 matching lines across 10 files, of which 8 take edits.

## Capabilities

### New Capabilities

None.

The rename rewords existing prose; it draws no new capability boundary.

### Modified Capabilities

- `adopter-onboarding` — the *Quick start from a fresh repository* requirement body renames its worked-example mention ("the worked example, dune-metadex, has verified it" becomes "the worked example, DUNE Metadex, has verified it"). Both its scenarios' When-steps ("When a visitor checks dune-metadex, the worked example the quick start cites") keep the slug: the visitor checks the repository at its slug, so the steps are machine-identity steps naming the checkout — #61's Given/When identity rule. That is every slug-bearing line in the spec: one rename, two keeps.

`experiment-references` (9 lines) and `store-identity` (3 lines) carry no delta: every occurrence is a Given/When/Then/And identity step naming the checkout, directory, or working tree that keeps the slug byte-for-byte. `docs-site` is untouched — the mirroring behavior is unchanged; only the mirrored prose changes.

## Impact

- **Files edited:** seven markdown files at apply time — `README.md`, `docs/index.md`, `docs/setup.md`, `docs/hsf-affiliation.md`, `glossary/domain.md`, `adr/0001`, `adr/0005` — plus this change's new `specs/adopter-onboarding/spec.md` delta; the main `openspec/specs/adopter-onboarding/spec.md` changes only at archive, when sync applies the delta (the #61 timing). The two all-keep spec files (`experiment-references`, `store-identity`) are not edited.
- **Documentation site:** the rename is reader-visible across the README, `docs/`, and the staged **reference content** mirror (ADR-0014) with no build-side change — no chrome, config, or tooling file contains the slug.
- **Code and tooling:** none — zero tracked non-markdown occurrences, so no code, config, or **workflow scaffolding** file moves.
- **Kit:** unaffected — no **kit version file** bump, no changelog entry, no **kit release**, no **kit release gate** wait (ADR-0009).
- **Untouched by rule:** `openspec/changes/archive/**` (29 files mention the slug), generated site output (`site/`, `.site-src/`), `eic-metadex` and `sphenix-metadex` naming (prospective adopters, no confirmed names), and every identifier — the repo slug, URLs, clone paths.
- **Readers:** HSF evaluators and adopter maintainers reading the README, the **documentation site**, and its reference mirror — and prospective adopters evaluating the worked example the quick start cites — read one consistent adopter name while every URL, path, and identity step they rely on keeps working unchanged.
- **Lifecycle:** conventional commits referencing (#81) on the `81-use-dune-metadex-name-in-prose` **issue branch**, reaching `main` only by pull-request merge, with `Closes #81` in the archive-phase commit only.
