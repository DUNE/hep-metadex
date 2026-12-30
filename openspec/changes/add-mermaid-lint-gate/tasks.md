> Verification approach for this change (issue #99 deliverables and out-of-scope;
> ADR-0020; design D1–D11, Risks): acceptance-suite scaffolding stays deferred —
> no `acceptance-tests/` exists to extend, the repository is zero-runtime, and
> the precedent from #47, #60, and #68 allocates acceptance wiring to its own
> change. The delta scenarios verify at their observable boundaries: the lint's
> scenarios through the unit-test suite (the check is a deterministic CLI
> boundary), the wiring scenarios by dogfooding — the carrier workflow runs the
> lint on this change's own pull request — the normalization, config-rule, and
> docs scenarios by inspection and `git diff`, and spec validation on
> `valid: true` (non-strict per ADR-0003 — fenced Gherkin is the single
> scenario source; the CLI's fenced-scenario step warnings are the known issue
> ADR-0003 records). The tool lands test-first per the apply guidance. File
> edits go through the senior-dev subagent in small batches, per the project
> context; senior-qa is not engaged — there is no acceptance wiring in this
> change. `tasks.md` is zone-neutral; the group headers below carry the BDD
> zone markers, and no commit mixes zones: the lint tool, the carrier, and the
> maintainer docs are code zone; the archived-document normalization and the
> `openspec/config.yaml` rule are specs zone (spec-as-source zone rules).

## 1. The lint tool, test-first (code zone)

- [x] 1.1 Via the senior-dev subagent, red: write `tools/mermaid_lint_test.py` failing-first — stdlib `unittest`, the module loaded by file path, scratch trees under the approved `/tmp/opencode` scratch area — covering the spec scenarios: extraction across all three corpus surfaces; the v1 taxonomy routing flowchart and sequence blocks; an unclassifiable block reported unchecked without failing; the explicit-paths surface scanning exactly the named artifact; an out-of-corpus path failing loudly; the semicolon class firing on sequence statement text and on entity forms inside it; the bare-`#` class firing in quoted flowchart labels and sequence messages while the `#35;` entity passes; the `<tag>` class firing on angle-bracket tokens while `<br/>` and `<br>` pass; `%%` comments never tripping a class; the declared residue (edge labels, subgraph titles, unquoted labels) not firing; every finding carrying file, block index, line number, matched text, hazard class, and the class's pasteable fix; exit codes 0 and 1; the PASS verdict naming the scanned and unchecked counts; and the scanned diagrams byte-identical after a run (design D4–D7; spec: `mermaid-lint-gate`, "Repo-local lint over the markdown corpus", "The lint flags three Mermaid hazard classes", "Every finding carries a pasteable fix and fails the run")
- [x] 1.2 Green: implement `tools/mermaid_lint.py` — stdlib-only, the `agent_pin_gate.py` pattern (argparse, user-facing error class, loud failure on unreadable inputs, PASS/FAIL verdict, pasteable fix, exit 0/1); positional path arguments with the corpus default (`openspec/`, `docs/`, `README.md`); detection per the design's region grammars (D5) and remedies (D6); run `uv run python -m unittest discover -s tools -p "*_test.py"` and confirm the whole tools suite is green, including the pre-existing suites
- [x] 1.3 Confirm the lint's verdict on the current tree: it flags exactly the latent bare-`#` findings — the 8 in archived change documents and the 2 in `docs/usage.md` — and nothing else (design D2, D10; the design's corpus inventory)
- [x] 1.4 Commit as `feat(tools): add the mermaid lint check (#99)` — `tools/` only

## 2. Corpus normalization (specs zone, then code zone — no commit mixes them)

- [x] 2.1 Via the senior-dev subagent, specs zone: normalize the 8 archived findings — flowchart quoted labels to the `#35;` entity, sequence messages to reworded text — changing only the flagged label or message text; confirm by `git diff` that nothing else in each archived artifact changes (design D10; spec: `mermaid-lint-gate`, "Latent corpus findings are normalized, flagged text only")
- [x] 2.2 Commit as `docs(archive): normalize latent bare-hash findings in archived mermaid diagrams (#99)` — specs-zone files only
- [x] 2.3 Code zone: normalize the 2 `docs/usage.md` findings the same way — flagged label text only
- [x] 2.4 Commit as `docs(usage): normalize latent bare-hash findings in the lifecycle diagram (#99)`
- [x] 2.5 Run `uv run tools/mermaid_lint.py` on the tree and confirm PASS — the gate's day-one green state (spec: `mermaid-lint-gate`, "The gate is green from day one")

## 3. Carrier workflow (code zone)

- [x] 3.1 Via the senior-dev subagent: create `.github/workflows/mermaid-lint.yml` — workflow name "Mermaid lint"; triggers `pull_request:`, `push: branches: [main]`, and `workflow_dispatch:`; `permissions: contents: read`; the DUNE-policy header comment; `actions/checkout@v7` (the ADR-0011 unified pin), shallow by default; one run step invoking `python3 tools/mermaid_lint.py` — stdlib-only, so no toolchain setup and no Actions beyond the pinned checkout (design D8; spec: `mermaid-lint-gate`, "The gate runs blocking on every pull request and push to main")
- [ ] 3.2 Commit as `ci(gate): run the mermaid lint on pull requests and pushes to main (#99)` — the workflow only

## 4. Authoring rule, maintainer docs, glossary (specs zone, then code zone)

- [ ] 4.1 Via the senior-dev subagent, specs zone: add the design-stage rule to `openspec/config.yaml`'s `rules: design:` list — requiring design artifacts that carry Mermaid diagrams to pass the lint at authoring time, naming the tool and its invocation (`uv run tools/mermaid_lint.py <artifact>`), zero findings before the design stage completes (design D9; spec: `mermaid-lint-gate`, "The design-stage authoring rule makes the gate the backstop")
- [ ] 4.2 Commit as `chore(openspec): require mermaid-bearing design artifacts to pass the mermaid lint (#99)` — the config edit, specs zone, separate from every code-zone commit (task-checkbox updates may ride along; `tasks.md` is zone-neutral)
- [ ] 4.3 Code zone: record the gate in `docs/maintainer.md` — a divergence-manifest row for `.github/workflows/mermaid-lint.yml` plus `tools/mermaid_lint.py` as repo-local maintainer automation that never ships (the `agent-pin-gate.yml`/`tools/agent_pin_gate.py` row pattern), and a Repository Configuration bullet stating what the lint checks, where it runs, and what its failure means (design D11; spec: `mermaid-lint-gate`, "Gate documentation in the maintainer guide")
- [ ] 4.4 Code zone: add the glossary term **Mermaid lint gate** to `glossary/technical.md` — the lint, its carrier workflow, and its design-stage rule, repo-local and never shipped (design D11; the glossary skill's standing convention)
- [ ] 4.5 Commit as `docs(maintainer): record the mermaid lint gate beside the gate documentation (#99)`

## 5. Verification, PR, and archive

- [ ] 5.1 Run `openspec validate add-mermaid-lint-gate --type change` and confirm `valid: true` (non-strict per ADR-0003; the CLI's fenced-scenario step warnings are the known issue ADR-0003 records)
- [ ] 5.2 Sweep the deliverables against issue #99's rules: the lint flags the three hazard classes with per-class pasteable fixes; every finding carries file, block index, line number, matched text, hazard class, and fix; the tool is stdlib-only with no network, node, or browser; the workflow runs on every pull request and push to `main`; the lint reports only and the archived normalization changed flagged label or message text alone; no kit copy-list path is touched — no kit version bump, no changelog section, no kit release (ADR-0009, ADR-0010)
- [ ] 5.3 After the planning PR merges to `main`, cut the apply branch per the apply workflow, push, and open the implementation PR referencing issue #99; confirm the mermaid lint gate itself runs green on the PR (dogfooding), alongside `openspec validate` and the repository's other checks
- [ ] 5.4 Present the implementation PR at the human review gate — link, checks status, change summary — and wait for explicit merge-time approval; merge only on that approval (openspec-git-discipline; a task-list step is not the approval and the gate exempts no change type)
- [ ] 5.5 After merge: run the kit release gate (`uv run tools/kit_release_gate.py 99`) and confirm it passes reporting no kit paths touched; archive then proceeds via the archive workflow with OpenSpec Sync and the repository's standing archive guidance
