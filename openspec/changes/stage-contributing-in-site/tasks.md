> Verification approach for this change (issue #83 deliverables and out-of-scope;
> ADR-0014's follow-up allocating acceptance-suite wiring to #20, extended by
> ADR-0018; design D5/D6, resolved): acceptance-suite scaffolding stays deferred
> to #20 — no `acceptance-tests/` exists to extend, and this change is
> staging-pass code plus a configuration comment and one glossary row. The
> delta scenarios verify at the CI boundary, the external observer here: the
> strict docs build (`zensical build --strict` over the enlarged staged tree)
> gates every pull request and push, backed by red-first unit tests in
> `tools/docs_site_test.py` (the existing regression home) and built-`site/`
> marker checks (design D6). Spec validation gates on `valid: true`
> (non-strict per ADR-0003 — fenced Gherkin is the single scenario source).
> Implementation and test edits go through the senior-dev subagent in small
> batches, per the project context; senior-qa is not engaged — there is no
> acceptance wiring in this change. `tasks.md` is zone-neutral; the ADR-0018
> pair, the spec delta, and this change's other artifacts ride the planning PR,
> and every group below is code zone (nothing under `openspec/` is edited at
> apply time beyond these checkboxes).

## 1. Generalized staged-page resolver — red first (code zone)

- [x] 1.1 Via the senior-dev subagent: add failing cases to `tools/docs_site_test.py` for the generalized resolver — root-relative links from a staged root-file page (the CONTRIBUTING.md shape at repo path `CONTRIBUTING.md`): `glossary/` and `adr/` file targets pass through byte-identical by staged geometry (count 0), `docs/` targets rewrite to the staged docs page relative from `reference/` with fragments preserved, `.github/` and `.agents/` targets rewrite to `{repo_url}/blob/main/{path}` GitHub URLs, and a trailing-slash directory target (`adr/`) maps to the GitHub tier; the guard leaves scheme-absolute URLs, `mailto:`, pure `#fragment` links, and `/root-absolute` paths untouched; and the behavior-preserving pass-through is pinned over the existing docs-link shapes — in-tree relative links (`setup.md`, `harnesses/opencode.md`) and geometry-preserving staged-page links stay byte-identical with count 0 (design D2/D3/D5; spec: `docs-site`, "Out-of-tree link resolution") — red for the right reason: the current matcher sees none of the root-relative targets
- [x] 1.2 Implement the generalization in `tools/docs_site.py` — widen the inline-link matcher to all relative targets behind the non-relative guard, add the trailing-slash directory rule to the tier resolution — and confirm the new cases go green with the existing rewrite, staging, and nav cases unbroken (design D2/D3/D7)
- [x] 1.3 Commit as `feat(docs): resolve root-relative staged-page links by the two-tier rule (#83)` — `tools/docs_site.py` plus `tools/docs_site_test.py`; code zone, nothing under `openspec/` uncommitted alongside

## 2. Single-file staged root — red first (code zone)

- [x] 2.1 Via the senior-dev subagent: add failing cases for the single-file root — the staged-roots table gains a file entry with exact-match semantics (`CONTRIBUTING.md` tiers in-site; look-alike paths such as `CONTRIBUTING.md.bak` do not); staging the file lands at `reference/CONTRIBUTING.md` through the shared page-staging helper with the repository source never modified; a missing source file stages nothing; and the landing-page flip — a docs page's `../CONTRIBUTING.md` link resolves to the staged page, not GitHub (design D1/D5; spec: `docs-site`, "Contribution-policy staging", "Out-of-tree link resolution") — red for the right reason: the table has no file entry and the staging driver has no single-file path
- [x] 2.2 Implement the single-file staging path and the exact-match tier check in `tools/docs_site.py`, wire it in `main()` beside the four directory roots, and confirm green (design D1/D7)
- [x] 2.3 Commit as `feat(docs): stage CONTRIBUTING.md as a single-file in-site root (#83)` — code zone

## 3. Generated Contributing navigation — red first (code zone)

- [x] 3.1 Via the senior-dev subagent: add failing cases for the ordered generated nav — the derivation returns the Contributing section before the Reference section, both appended after the committed docs sections; the Contributing entry is titled from the staged page's H1 and lives in the derived `.site-src.toml` only; the committed `zensical.toml` is never modified; and when no pages stage, nothing is appended (design D4/D5; spec: `docs-site`, "Site landing page and full navigation") — red for the right reason: the derivation returns a single Reference section and `derive_config_text` appends only one
- [x] 3.2 Implement the ordered-sections derivation and extend `derive_config_text` to append the list, and confirm green (design D4/D7)
- [x] 3.3 Commit as `feat(docs): derive the Contributing section before Reference in the generated nav (#83)` — code zone

## 4. Configuration comment and glossary row (code zone)

- [x] 4.1 Update `zensical.toml`'s header comment: the wrapper stages CONTRIBUTING.md as a fifth single-file root beside the four reference roots and derives the Contributing section before the Reference navigation; the hosting-move edit set is unchanged (`repo_url`, `site_url`, the avatar URL) (design, Migration Plan)
- [x] 4.2 Add the **in-site root** row to `glossary/technical.md` — a new row only, no edits to existing content, citing ADR-0018 where load-bearing (proposal, Glossary term bullet; ADR-0018 follow-up)
- [x] 4.3 Commit the comment as `docs(site): name the CONTRIBUTING.md staged root in the config header comment (#83)` and the glossary row as `docs(glossary): define in-site root (#83)` — code zone

## 5. Strict-build verification on the enlarged site (code zone)

- [x] 5.1 Run `uv run tools/docs_site.py build` locally: strict mode exits green over the enlarged site with zero invalid links and zero invalid anchors, the staged-page count growing by exactly one Contributing page (design D6; spec: `docs-site`, "Contribution-policy staging", "Strict link validation gate")
- [x] 5.2 Built-HTML marker checks on `site/`: the sidebar presents the Contributing section between Maintainers and Reference; the landing page's Contributing bullet resolves to the staged page, not GitHub; on the staged page one glossary link resolves to the staged glossary page, one `docs/` link resolves to the staged docs page, the `.github/` and `.agents/` links resolve to GitHub, and the `adr/` directory link resolves to GitHub; the fenced code block renders with its example commit lines intact; no staged copy carries front-matter (design D6; spec: `docs-site`, "Out-of-tree link resolution", "Site landing page and full navigation")
- [x] 5.3 Change-scope sweep: `git status` shows zero edits under `docs/`, `CONTRIBUTING.md`, `openspec/specs/`, and `openspec/changes/archive/`; the `glossary/` diff is exactly the one new row; no path on `KIT-MANIFEST.yaml`'s copy-list is touched and no `.metadex-kit` bump occurs, so the **Kit reminder** stays green (spec: `docs-site`, "Contribution-policy staging", "Documentation paths and scaffolding untouched")

## 6. Verification and completion

- [ ] 6.1 After the planning PR merges to `main`, cut the apply branch `83-apply-stage-contributing-in-site` per the apply workflow, push, and open the implementation PR referencing issue #83; confirm the strict docs gate runs green on the PR and that nothing is published from it (spec: `docs-site`, "Publish to GitHub Pages on main")
- [ ] 6.2 Run `openspec validate stage-contributing-in-site --type change` and confirm `valid: true` (non-strict per ADR-0003; fenced scenarios are the single source — the CLI's step-detection warnings are the known issue ADR-0003 records)
- [ ] 6.3 Sweep the deliverables against issue #83's rules: CONTRIBUTING.md remains at the repository root, unedited; the staged page is reachable through a titled navigation entry with its title in configuration; the landing page's existing relative link resolved to the staged page with no docs-source edit; the staged page's links resolved by the two tiers — `glossary/`, `adr/`, and `docs/` targets in-site, `.github/` and `.agents/` targets as GitHub URLs, fragments preserved, the fenced code block untouched; and no kit-owned path was touched with no kit version bump (spec: `docs-site`, delta requirements)
- [ ] 6.4 Present the implementation PR at the human review gate — link, checks status, change summary — and wait for explicit merge-time approval; a completed checkbox is not approval (**Human review gate**; `openspec-git-discipline`)
- [ ] 6.5 Only on the user's explicit merge approval: merge the implementation PR and confirm the next Pages deploy from `main` serves the staged Contributing page — the Contributing section renders in the sidebar before Reference, and the landing page's Contributing bullet navigates in-site without a GitHub bounce (spec: `docs-site`, added and modified requirements)
- [ ] 6.6 Confirm the source-tree invariant on the merged diff: no file under `glossary/`, `adr/`, `openspec/specs/`, or `openspec/changes/archive/` changed except the declared deliverables — the one `glossary/technical.md` row; the ADR-0018 pair reached `main` with the planning PR (ADR-0018; spec: `docs-site`, "Contribution-policy staging")
