> Verification approach for this change (issue #81 deliverables and out-of-scope; ADR-0017; design D1–D6, Risks): acceptance-suite scaffolding stays deferred — no `acceptance-tests/` exists to extend, the repository is zero-runtime, and the precedent from #61 (with #47, #60, and #68) allocates acceptance wiring to its own change (#20, per ADR-0006). The delta scenario verifies at its observable boundary: the `adopter-onboarding` requirement-body text through the post-rename audit and spec validation on `valid: true` (non-strict per ADR-0003 — fenced Gherkin is the single scenario source). The loop is doc-lint-shaped and check-first (design D4): the expected-diff audit is recorded before any edit and re-run after. File edits go through the senior-dev subagent in small batches, per the project context; senior-qa is not engaged — there is no acceptance wiring in this change. `tasks.md` is zone-neutral; groups 2–3 are code zone, and no `openspec/specs/**` file is edited at apply time — the main spec changes only at archive, as specs-zone work on `main` (design D2, D5). The **kit release gate** still runs at archive per the archive guidance and passes with no kit paths touched (design D3).

## 1. Baseline audit — the red side (working materials; nothing committed)

- [x] 1.1 Re-run the slug survey over the non-archived markdown corpus (exclude gitignored `site/` and `.site-src/`, `openspec/changes/archive/`, and this change's own directory `openspec/changes/use-dune-metadex-name-in-prose/`), classify every matching line by design D1's three tiers, and record the expected rename set — file, line, old → new — as the working audit manifest; derive counts from the working tree, never from the issue's survey table
- [x] 1.2 Record the identifier keep-list assertions with their match counts: the two `docs/setup.md` PR-link URLs (`github.com/DUNE/dune-metadex/pull/4` and `/pull/6`), the fourteen Given/When/Then/And identity steps across the `experiment-references` (9), `store-identity` (3), and `adopter-onboarding` (2) specs, and repo paths such as `dune-metadex/openspec/changes`
- [x] 1.3 Confirm the expected shape before editing: seven non-`openspec/` markdown files carry renames (`README.md`, `docs/index.md`, `docs/setup.md`, `docs/hsf-affiliation.md`, `glossary/domain.md`, `adr/0001`, `adr/0005`), the `adopter-onboarding` main spec changes only at archive via sync, the two all-keep spec files stay untouched, "DUNE Metadex" appears nowhere in the corpus outside this change's own artifacts, and zero git-tracked non-markdown files match

## 2. Markdown corpus rename (code zone; via the senior-dev subagent in small batches)

- [x] 2.1 Batch 1 — `README.md` and `docs/index.md`: apply the audit manifest per D1 — link display text renames to "DUNE Metadex" while the `github.com/DUNE/dune-metadex` URLs keep byte-for-byte
- [x] 2.2 Batch 2 — `docs/setup.md` and `docs/hsf-affiliation.md`: the link display texts and the one narrative sentence ("dune-metadex landed the workflow…") rename; the two PR-link URLs keep byte-for-byte; the hsf-affiliation bold link display text renames (`[**DUNE Metadex**](…)`)
- [x] 2.3 Batch 3 — `glossary/domain.md`: both occurrences rename — the **experiment repository** term's example link display text and the guidance list's "like DUNE Metadex, eic-metadex, or sphenix-metadex" (eic-metadex and sphenix-metadex keep their slugs: no confirmed names)
- [x] 2.4 Batch 4 — the two ADR records: `adr/0001`'s Follow-up line and `adr/0005`'s two hosting sentences rename; each record's Status, Date, considered options, decision outcome, and consequences stay unchanged apart from the brand rendering
- [x] 2.5 Commit the corpus per area with conventional subjects referencing (#81) — e.g. `docs(readme):`, `docs(setup):`, `docs(glossary):`, `docs(adr):` — keeping each batch's commit scoped to its files

## 3. Verification battery — the green side

- [x] 3.1 Re-run the audit: every expected rename applied (12 lines, 13 occurrences); every residual `dune-metadex` occurrence classifies as identifier or identity step; every keep-list assertion matches byte-for-byte (16 kept lines); "DUNE Metadex" appears at each expected site
- [x] 3.2 `openspec validate use-dune-metadex-name-in-prose --type change` and `openspec validate --specs`: `valid: true` on both (non-strict per ADR-0003; the fenced-scenario step warnings are the known issue every existing spec carries)
- [x] 3.3 `uv run tools/docs_site.py build`: the strict build passes with zero invalid links and anchors across the renamed docs and staged **reference content**, and the rendered site carries the "DUNE Metadex" name
- [x] 3.4 `uv run python -m unittest discover -s tools -p "*_test.py"`: the **maintainer toolchain** suite stays green — a regression check proving no tooling file moved
- [x] 3.5 Sweep the deliverables against issue #81's rules: identifiers byte-for-byte everywhere (zero git-tracked non-markdown matches); ADR decision content untouched beyond brand rendering; `openspec/changes/archive/**`, `site/`, `.site-src/`, kit files, workflows, and code untouched; no kit version bump and no changelog entry landed; `eic-metadex` and `sphenix-metadex` untouched

## 4. Implementation PR — open, then gate

- [x] 4.1 After the planning PR merges to `main`, cut the apply branch `81-apply-use-dune-metadex-name-in-prose` per the apply workflow, push, and open the implementation PR referencing issue #81; confirm the checks green: spec validation and the docs site build (the **kit reminder** stays green by construction — no kit path changes)
- [ ] 4.2 Present the implementation PR at the **human review gate** — link, checks status, change summary — and wait for explicit merge-time approval; merge only on that approval (openspec-git-discipline; a task-list step is not the approval and the gate exempts no change type)

## 5. Archive — after the implementation PR merges (specs zone on `main`)

- [ ] 5.1 Run the **kit release gate**: `uv run tools/kit_release_gate.py 81` — it passes with no kit paths touched (design D3); on any failure, apply its pasteable fix; never a second bump (ADR-0010)
- [ ] 5.2 Run OpenSpec Sync: the delta applies to the main spec — `adopter-onboarding`'s requirement body reads "the worked example, DUNE Metadex, has verified it" while its scenario steps keep the slug — commit as `docs(specs): sync main specs from use-dune-metadex-name-in-prose (#81)`
- [ ] 5.3 Re-run `openspec validate --all` on the synced tree: `valid: true`
- [ ] 5.4 Archive the change per the archive workflow; the archive commit is the one place `Closes #81` appears (AGENTS.md commit rules; design Migration Plan)
