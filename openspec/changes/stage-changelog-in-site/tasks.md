> Verification approach for this change (issue #116 deliverables and out-of-scope;
> ADR-0014's follow-up allocating acceptance-suite wiring to #20; design D5/D6,
> resolved): acceptance-suite scaffolding stays deferred to #20 — no
> `acceptance-tests/` exists to extend, and this change is staging-pass code plus
> a configuration comment and two glossary rows. The delta scenarios verify at
> the CI boundary, the external observer here: the strict docs build
> (`zensical build --strict` over the enlarged staged tree) gates every pull
> request and push, backed by red-first unit tests in `tools/docs_site_test.py`
> (the existing regression home) and built-`site/` marker checks (design D4/D6).
> Spec validation gates on `valid: true` (non-strict per ADR-0003 — fenced
> Gherkin is the single scenario source). Implementation and test edits go
> through the senior-dev subagent in small batches, per the project context;
> senior-qa is not engaged — there is no acceptance wiring in this change.
> `tasks.md` is zone-neutral; the spec delta and this change's other artifacts
> ride the planning PR, and every group below is code zone (nothing under
> `openspec/` is edited at apply time beyond these checkboxes).

## 1. Single-file root entry — red first (code zone)

- [x] 1.1 Via the senior-dev subagent: add failing cases to `tools/docs_site_test.py` for the changelog's file-tier membership and staging — a docs page's `../CHANGELOG.md` link resolves to the staged page at `reference/CHANGELOG.md` (the usage-page flip), look-alike paths such as `CHANGELOG.md.bak` resolve to the GitHub tier by the file entry's exact-match semantics, staging the file lands at `reference/CHANGELOG.md` through the shared page-staging helper with the repository source never modified, and a missing source file stages nothing (design D1/D5; spec: `docs-site`, "Changelog staging", "Out-of-tree link resolution") — red for the right reason: the file-tier tuple has no CHANGELOG.md entry
- [x] 1.2 Implement the tuple entry in `tools/docs_site.py` — `CHANGELOG.md` joins `_IN_SITE_FILES`, staging-path and tier-check mechanics unchanged, docstrings updated — and confirm the new cases go green with the existing rewrite, staging, and nav cases unbroken (design D1/D5)
- [x] 1.3 Commit as `feat(docs): stage CHANGELOG.md as a single-file in-site root (#116)` — `tools/docs_site.py` plus `tools/docs_site_test.py`; code zone, nothing under `openspec/` uncommitted alongside

## 2. Positioned flat Reference entry — red first (code zone)

- [x] 2.1 Via the senior-dev subagent: add failing cases for the derived navigation — the Reference list carries the staged changelog as a direct titled entry between the Specifications and Change Archive subsections with no subsection wrapper; the entry's title derives from the staged page's first H1; the entry keeps its position after the Specifications anchor when that subsection's pages are absent, and is omitted when the changelog page does not stage; no top-level Changelog section exists; and the Contributing section stays first and unchanged (design D2/D5; spec: `docs-site`, "Site landing page and full navigation") — red for the right reason: the derivation builds top-level sections per file keyed by the section-title table and inserts nothing inside the Reference list
- [x] 2.2 Implement the flat-entry derivation in `tools/docs_site.py` — the top-level section loop iterates the section-title table's keys instead of the file tuple, and a new positioned flat-entry table maps `CHANGELOG.md` to its Specifications anchor with `derive_reference_nav` emitting the entry after the anchor's position (design D2/D5) — and confirm green
- [x] 2.3 Commit as `feat(docs): place the staged changelog as a direct entry in the Reference nav (#116)` — code zone

## 3. Config header comment and glossary rows (code zone)

- [ ] 3.1 Update `zensical.toml`'s header comment: the wrapper stages CHANGELOG.md as the second single-file root beside CONTRIBUTING.md and places its page as a direct entry inside the Reference navigation; the committed nav and the hosting-move edit set are unchanged (`repo_url`, `site_url`, the avatar URL) (design, Migration Plan)
- [ ] 3.2 Amend the two `glossary/technical.md` rows per design D3 — wording-only, no renames, no new terms: **reference content**'s definition drops "under a Reference navigation section" so the term states its four-source-roots fact, and **in-site root**'s example wording becomes the plural "single files such as CONTRIBUTING.md and CHANGELOG.md"
- [ ] 3.3 Commit the comment as `docs(site): name the CHANGELOG.md staged root in the config header comment (#116)` and the glossary rows as `docs(glossary): align the reference content and in-site root rows with the second single-file root (#116)` — code zone

## 4. Strict-build verification on the enlarged site (code zone)

- [ ] 4.1 Run `uv run tools/docs_site.py build` locally: strict mode exits green over the enlarged site with zero invalid links and zero invalid anchors, the staged-page count growing by exactly one changelog page (design D6; spec: `docs-site`, "Changelog staging", "Strict link validation gate")
- [ ] 4.2 Built-HTML marker checks on `site/` (design D4/D6): the sidebar presents the changelog as a direct entry inside the Reference section between Specifications and Change Archive, with the Contributing section unchanged before it and no top-level Changelog section; the usage page's "Watch what changed" bullet resolves to the staged changelog page, not GitHub; on the staged page the ADR-0009 link resolves to the staged ADR page and the scheme-absolute links pass through untouched; a defined version heading (the `[1.2.2]` heading) navigates to its GitHub release tag while the `[1.2.3]` heading renders as plain text — the source's current state, recorded as such, not a regression
- [ ] 4.3 Change-scope sweep: `git status` shows zero edits under `docs/`, `CHANGELOG.md`, `openspec/specs/`, and `openspec/changes/archive/`; the `glossary/` diff is exactly the two amended rows; no path on `KIT-MANIFEST.yaml`'s copy-list is touched and no `.metadex-kit` bump occurs, so the **Kit reminder** stays green (spec: `docs-site`, "Changelog staging", "Documentation paths and scaffolding untouched")

## 5. Verification and completion

- [ ] 5.1 After the planning PR merges to `main`, cut the apply branch `116-apply-stage-changelog-in-site` per the apply workflow, push, and open the implementation PR referencing issue #116; confirm the strict docs gate runs green on the PR and that nothing is published from it (spec: `docs-site`, "Publish to GitHub Pages on main")
- [ ] 5.2 Run `openspec validate stage-changelog-in-site --type change` and confirm `valid: true` (non-strict per ADR-0003; fenced scenarios are the single source — the CLI's step-detection warnings are the known issue ADR-0003 records)
- [ ] 5.3 Sweep the deliverables against issue #116's rules: CHANGELOG.md remains at the repository root, unedited; the staged page appears as a direct titled entry between the Specifications and Change Archive subsections with its title from the staged page's first H1 carried in configuration; no top-level Changelog section exists and the Contributing section and its position are unchanged; usage.md's existing relative link resolved to the staged page with no docs-source edit; the changelog's own links resolved by the two tiers — its ADR-0009 link to the staged ADR page, its absolute links untouched; and no kit-owned path was touched with no kit version bump (spec: `docs-site`, delta requirements)
- [ ] 5.4 Present the implementation PR at the **human review gate** — link, checks status, change summary — and wait for explicit merge-time approval; a completed checkbox is not approval (`openspec-git-discipline`)
- [ ] 5.5 Only on the user's explicit merge approval: merge the implementation PR and confirm the next Pages deploy from `main` serves the staged changelog — the direct Reference entry renders between Specifications and Change Archive, and the usage page's changelog bullet navigates in-site without a GitHub bounce (spec: `docs-site`, added and modified requirements)
- [ ] 5.6 Confirm the source-tree invariant on the merged diff: no file under `glossary/`, `adr/`, `openspec/specs/`, or `openspec/changes/archive/` changed except the declared deliverables — the two `glossary/technical.md` rows; the change's planning artifacts reached `main` with the planning PR (ADR-0018; spec: `docs-site`, "Changelog staging")
