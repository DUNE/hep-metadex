> Verification approach for this change (issue #48 deliverables and out-of-scope;
> ADR-0007's follow-up allocating acceptance-suite wiring to #20; ADR-0014;
> design D6–D8, resolved): acceptance-suite scaffolding stays deferred to #20 —
> no `acceptance-tests/` exists to extend, and this change is staging-pass code
> plus configuration comment and glossary rows. The delta scenarios verify at
> the CI boundary, the external observer here: the strict docs build
> (`zensical build --strict` over the enlarged staged tree) gates every pull
> request and push, backed by red-first unit tests in `tools/docs_site_test.py`
> (the existing regression home) and built-`site/` marker checks (design D8).
> Spec validation gates on `valid: true` (non-strict per ADR-0003 — fenced
> Gherkin is the single scenario source). Implementation and test edits go
> through the senior-dev subagent in small batches, per the project context;
> senior-qa is not engaged — there is no acceptance wiring in this change.
> `tasks.md` is zone-neutral; every group below is code zone (nothing under
> `openspec/` is edited at apply time beyond these checkboxes).

## 1. Two-tier rewrite resolver — red first (code zone)

- [x] 1.1 Via the senior-dev subagent: add failing cases to `tools/docs_site_test.py` for the two-tier resolver — a `../`-escaping link whose target sits under each of the four in-site roots (`glossary/`, `adr/`, `openspec/specs/`, `openspec/changes/archive/`) rewrites to its `reference/<repo-path>` staged URL (relative from the staging root, fragment preserved), while remaining root targets (README, CONTRIBUTING, LICENSE, `.github/`, `openspec/config.yaml`, `openspec/schemas/…`) keep the `{repo_url}/blob/main/{path}` form; fenced code blocks stay untouched (design D3/D7; spec: `docs-site`, "Out-of-tree link resolution") — *apply note: 13 tests red for the right reason (8 FAILs on the superseded single-tier output, 5 ERRORs on the missing page-parameterized rewriter); superseded glossary/ADR expectations updated in place, GitHub-tier/fragment/fence/count guards stay green; two superseded test names renamed to match the new tier*
- [x] 1.2 Implement the resolver in `tools/docs_site.py` — a staged-roots table plus a generalized target resolution behind the existing line rewriter — and confirm the new cases go green with the existing rewrite cases unbroken (design D3/D7) — *apply note: staged-roots table + `rewrite_page_links(text, repo_url, page_repo_path)` with `_resolve_link_target` resolver; 34/34 docs_site tests green; full tools suite 62 tests with only the pre-existing `kit_release_gate_test` failure, verified identical at HEAD; real-corpus sanity: 93 reference-tier + 15 GitHub-tier rewrites, `glossary/technical.md` passes through byte-identical*
- [ ] 1.3 Commit as `feat(docs): resolve out-of-tree links two-tier with in-site reference targets (#48)` — `tools/docs_site.py` plus `tools/docs_site_test.py`; code zone, nothing under `openspec/` uncommitted alongside

## 2. Reference staging — red first (code zone)

- [x] 2.1 Via the senior-dev subagent: add failing cases for staging the four roots — pages land at `reference/<repo-path>` mirroring repository layout; each archived change stages its canonical planning artifacts (`proposal.md`, `design.md`, `adr.md`, `tasks.md`, `specs/**/spec.md`); `*.council.md`, `*-glossary-reference.md`, and non-markdown files (`.openspec.yaml` stamps, `.gitkeep`) stay unstaged; a staged page's link escaping the staged set resolves two-tier (in-site root → staged page, `docs/` target → staged docs page, otherwise GitHub URL), while the glossary→ADR geometry links pass through unrewritten (design D1/D2/D3) — *apply note: 17 tests red on the missing `stage_reference_root`/`stage_reference_content` API with all 34 prior tests green; the uniform `.md`-minus-companion-suffixes rule yields exactly the five canonical artifacts per archived change*
- [x] 2.2 Implement the per-root staging functions in `tools/docs_site.py`, reusing the wipe-and-copy staging model, and confirm green (design D7) — *apply note: `stage_reference_root` + `stage_reference_content` with a shared `_stage_markdown_page` helper that `stage_docs` also uses; missing roots skip silently (total function; real repo has all four); 51/51 docs_site tests green; full suite has only the pre-existing `kit_release_gate_test` failure; real-corpus sanity: 90 reference pages stage (glossary 2, ADRs 14 — ADR-0014 landed with this change's own planning, superseding design D2's count-of-the-day estimate of 89 — specs 11, archive 63), zero companion/non-markdown files, `glossary/technical.md` staged byte-identical, 0 staged-page rewrites as design D3 predicted*
- [ ] 2.3 Commit as `feat(docs): stage glossary, ADRs, specs, and change archives into the build tree (#48)`

## 3. Derived Reference navigation — red first (code zone)

- [x] 3.1 Via the senior-dev subagent: add failing cases for nav derivation — the derived config's `nav` carries the committed docs sections untouched followed by a Reference section with Glossary, ADRs, Specifications, and Change Archive subsections; Change Archive groups each change's canonical artifacts (three nesting levels); titles are the page's H1 where one exists and deterministic artifact-plus-change labels for the H2-starting planning artifacts; derivation is deterministic across runs and adds no front-matter to any staged copy; the committed `zensical.toml` is never modified (design D5) — *apply note: 20 tests red on the missing `derive_reference_nav` API and `derive_config_text`'s single-argument signature, all 51 prior tests green; one broken test-side ordering assertion fixed during green (implementation unchanged)*
- [x] 3.2 Implement the nav-derivation function feeding the derived-config emitter, and confirm green (design D5/D7) — *apply note: `derive_reference_nav(staging_dir)` + `derive_config_text(config, reference_nav=None)` (additive); titles are H1-driven (real archived `adr.md` files carry `# ADR Review Manifest`, so they title by H1 — the `ADR — <change-dir>` label applies only to genuinely H2-starting fakes), untitled pages fail loud via `DocsSiteError`, and the heading scan skips fenced code blocks; 71/71 docs_site tests green, only the pre-existing `kit_release_gate_test` failure in the full suite; real-corpus sanity: Reference nav = Glossary 2 + ADRs 14 + Specifications 11 + Change Archive 63 in 11 groups, committed sections untouched, and a real `uv run tools/docs_site.py build` passes `zensical build --strict` with "No issues found" over 7 docs + 90 reference pages*
- [ ] 3.3 Commit as `feat(docs): derive the Reference navigation from the staged reference tree (#48)`

## 4. Configuration comment and glossary rows (code zone)

- [ ] 4.1 Update `zensical.toml`'s header comment: the wrapper stages the four reference roots and derives the Reference navigation; the hosting-move edit set is unchanged (`repo_url`, `site_url`, the avatar URL) (design, Migration Plan)
- [ ] 4.2 Add the two new rows to `glossary/technical.md` — **reference content** and **two-tier link rewrite** — new rows only, no edits to existing content (user-confirmed grill decision; proposal, Glossary terms bullet)
- [ ] 4.3 Commit the comment as `docs(site): describe reference staging in the config header comment (#48)` and the glossary rows as `docs(glossary): define reference content and two-tier link rewrite (#48)`

## 5. Strict-build verification on the enlarged site (code zone)

- [ ] 5.1 Run `uv run tools/docs_site.py build` locally: strict mode exits green over the enlarged site (~96 pages) with zero invalid links and zero invalid anchors, cross-links among staged ADRs, specs, and glossary entries included (design D8; spec: `docs-site`, "Reference-content staging", "Strict link validation gate")
- [ ] 5.2 Built-HTML marker checks on `site/`: the sidebar carries the Reference section with its four subsections; one staged ADR page and one glossary page render; one staged spec page renders its Gherkin fence with content intact (highlighted if the theme's highlighter knows `gherkin`, plain otherwise); a docs page's glossary link resolves to the staged `reference/` page, not GitHub; a remaining-root link (`.github/workflows/validate.yml` or `openspec/config.yaml`) still resolves to GitHub; no staged copy carries front-matter (design D8/D4; spec: `docs-site`, "Site landing page and full navigation")
- [ ] 5.3 Change-scope sweep: `git status` shows zero edits under `docs/`, `openspec/specs/`, and `openspec/changes/archive/`; `adr/` and `glossary/` diffs are exactly the ADR-0014 pair and the two new rows; no path on KIT-MANIFEST.yaml's copy-list is touched (spec: `docs-site`, "Reference-content staging", "Documentation paths and scaffolding untouched")

## 6. Verification and completion

- [ ] 6.1 After the planning PR merges to `main`, cut the apply branch per the apply workflow, push, and open the implementation PR referencing issue #48; confirm the strict docs gate runs green on the PR and that nothing is published from it (spec: `docs-site`, "Publish to GitHub Pages on main")
- [ ] 6.2 Run `openspec validate publish-reference-content-in-site --type change` and confirm `valid: true` (non-strict per ADR-0003; fenced scenarios are the single source — the CLI's step-detection warnings are the known issue ADR-0003 records)
- [ ] 6.3 Sweep the deliverables against issue #48's rules: glossary, ADR, spec, and change-archive content is readable as site pages under the Reference section; the 93 glossary-and-ADR links from docs pages resolve in-site; the 15 remaining out-of-tree links resolve as absolute GitHub URLs; docs sources keep their relative, org-neutral `../` links; no source under the four roots was moved, renamed, or edited; the kit reminder stays green with no `.metadex-kit` bump (spec: `docs-site`, delta requirements)
- [ ] 6.4 Merge the implementation PR; confirm the next Pages deploy from `main` serves the enlarged site — the Reference section renders in the sidebar, staged pages are reachable without leaving the site, and in-site links navigate without a GitHub bounce (spec: `docs-site`, added and modified requirements)
- [ ] 6.5 Confirm the source-tree invariant on the merged diff: no file under `glossary/`, `adr/`, `openspec/specs/`, or `openspec/changes/archive/` changed except the declared deliverables (ADR-0014 with its companion, the two glossary rows) (ADR-0014; spec: `docs-site`, "Reference-content staging")
