> Verification approach for this change (issue #61 deliverables and out-of-scope; ADR-0017; design D1–D7, Risks): acceptance-suite scaffolding stays deferred — no `acceptance-tests/` exists to extend, the repository is zero-runtime, and the precedent from #47, #60, and #68 allocates acceptance wiring to its own change (#20, per ADR-0006). The delta scenarios verify at their observable boundaries: the docs-site landing scenario through the strict site build and the rendered `site_name`, the store-identity and bootstrap-command text scenarios through the post-rename audit and spec validation on `valid: true` (non-strict per ADR-0003 — fenced Gherkin is the single scenario source). The loop is doc-lint-shaped and check-first (design D5): the expected-diff audit is recorded before any edit and re-run after. File edits go through the senior-dev subagent in small batches, per the project context; senior-qa is not engaged — there is no acceptance wiring in this change. `tasks.md` is zone-neutral; groups 2–4 are code zone, and no `openspec/specs/**` file is edited at apply time — the main specs change only at archive, as specs-zone work on `main` (design D2, D6).

## 1. Baseline audit — the red side (working materials; nothing committed)

- [x] 1.1 Re-run the slug survey over the non-archived markdown corpus (exclude gitignored `site/` and `.site-src/`, `openspec/changes/archive/`, this change's own directory `openspec/changes/use-hep-metadex-name-in-prose/`, and the new `adr/0017` record), classify every matching line by design D1's three tiers, and record the expected rename set — file, line, old → new — as the working audit manifest; derive counts from the working tree, never from the issue's survey table
- [x] 1.2 Record the identifier keep-list assertions with their match counts: `--store hep-metadex`, `id: hep-metadex`, `github.com/DUNE/hep-metadex` URLs, the `hep-metadex-bootstrap` command and asset names, the `hep-metadex-*` namespace, release tag URLs, and the pyproject name
- [x] 1.3 Confirm the expected shape before editing: 22 markdown files carry edits (19 at apply time; the docs-site, store-identity, and bootstrap-command main specs change only at archive), the six identifier-only files stay untouched (CONTRIBUTING.md, `docs/governance.md`, `adr/0012`, and the experiment-references, adopter-onboarding, kit-releases specs), and "HEP Metadex" appears nowhere in the corpus outside this change's own artifacts

## 2. Markdown corpus rename (code zone; via the senior-dev subagent in small batches)

- [x] 2.1 Batch 1 — README.md, `docs/index.md`, `docs/usage.md`: apply the audit manifest per D1 (the README H1 and narrative lines rename; URLs, clone/register commands, and config values keep)
- [x] 2.2 Batch 2 — `docs/setup.md`, `docs/hsf-affiliation.md`, `docs/maintainer.md`: the Mermaid display label and fenced-config comments rename while literal-content labels (`ROOT["hep-metadex/"]`, `references: hep-metadex`) and CLI values keep; the hsf-affiliation "suitable name" row presents "HEP Metadex" as the project name — a high-energy physics metadata management reference, deliberately org-neutral — with the repo slug noted as the identifier that survives a hosting move
- [x] 2.3 Batch 3 — `glossary/domain.md` and `glossary/technical.md`: the five prose lines rename in place; `--store hep-metadex` and the `/hep-metadex-bootstrap` command name keep
- [x] 2.4 Batch 4 — the nine accepted ADR records: prose mentions rename; each record's Status, Date, considered options, decision outcome, and consequences stay unchanged apart from the brand rendering; `adr/0012` is untouched (identifier-only)
- [x] 2.5 Batch 5 — the kit-owned `.opencode/commands/hep-metadex-bootstrap.md` (the **Bootstrap command** source): prose mentions rename; every id, path, URL, asset name, and quoted doctor output keeps byte-for-byte
- [x] 2.6 Commit the corpus per area with conventional subjects referencing (#61) — e.g. `docs(readme):`, `docs(usage):`, `docs(glossary):`, `docs(adr):`, `docs(kit):` — keeping each batch's commit scoped to its files

## 3. Site chrome and kit release files (code zone)

- [x] 3.1 `zensical.toml`: `site_name` becomes "HEP Metadex" and the header comment's first line matches; `site_url` and `repo_url` keep the slug — commit as `docs(site): set the site name to HEP Metadex (#61)`
- [x] 3.2 `tools/docs_site.py`: the module docstring's first line names the HEP Metadex documentation site — ride the 3.1 commit or commit separately as `chore(tools):` referencing (#61)
- [x] 3.3 `.metadex-kit`: `version: 1.2.1` → `version: 1.2.2` — commit as `chore(release): bump kit version to 1.2.2 (#61)`; merging this commit cuts the release
- [x] 3.4 `CHANGELOG.md`: rename the header sentence ("All notable changes to the HEP Metadex workflow scaffolding…") and add the `[1.2.2]` "Fixed" entry — dated, referencing (#61), describing the kit-shipped prose rename in the Bootstrap command source and the standalone asset republish, with the tag link — commit as `docs(changelog): record the 1.2.2 kit release (#61)`

## 4. Verification battery — the green side

- [x] 4.1 Re-run the audit: every expected rename applied; every residual `hep-metadex` occurrence classifies tier 1 or tier 2; every keep-list assertion matches byte-for-byte; "HEP Metadex" appears at each expected site
- [x] 4.2 `openspec validate use-hep-metadex-name-in-prose --type change` and `openspec validate --specs`: `valid: true` on both (non-strict per ADR-0003; the fenced-scenario step warnings are the known issue every existing spec carries)
- [x] 4.3 `uv run tools/docs_site.py build`: the strict build passes with zero invalid links and anchors across the renamed docs and staged **reference content**, and the rendered site carries the "HEP Metadex" name
- [x] 4.4 `uv run python -m unittest discover -s tools -p "*_test.py"`: the **maintainer toolchain** suite stays green (only the docstring line changed)
- [x] 4.5 Sweep the deliverables against issue #61's rules: identifiers byte-for-byte everywhere; ADR decision content untouched beyond brand rendering; `openspec/changes/archive/**`, `site/`, `.site-src/`, `KIT-MANIFEST.yaml`, `openspec/config.yaml`, `.github/**`, `tools/docs_site_test.py` fixtures, and the avatar URLs untouched; historical changelog entries untouched beyond the header sentence

## 5. Implementation PR — open, then gate

- [x] 5.1 After the planning PR merges to `main`, cut the apply branch `61-apply-use-hep-metadex-name-in-prose` per the apply workflow, push, and open the implementation PR referencing issue #61; confirm the checks green: spec validation, the docs site build, and the kit reminder satisfied by the in-PR bump
- [x] 5.2 Present the implementation PR at the **human review gate** — link, checks status, change summary — and wait for explicit merge-time approval; merge only on that approval (openspec-git-discipline; a task-list step is not the approval and the gate exempts no change type)
- [x] 5.3 On merge, confirm the release workflow cuts v1.2.2: the tag, the bundle, the standalone `hep-metadex-bootstrap.md` asset republished from the renamed source (same filename, new checksum), `SHA256SUMS` covering both, and the release body sourced from the `[1.2.2]` changelog section

## 6. Archive — after the v1.2.2 release is published (specs zone on `main`)

- [x] 6.1 Run the **kit release gate**: `uv run tools/kit_release_gate.py 61` — on any failure, apply its pasteable fix; never a second bump (ADR-0010)
- [x] 6.2 Run OpenSpec Sync: the three deltas apply to the main specs, and the store-identity `## Purpose` line renames in the same sync unit ("Defines hep-metadex's behavior…" → "Defines HEP Metadex's behavior…") because the delta vocabulary cannot express Purpose edits (design D2) — commit as `docs(specs): sync main specs from use-hep-metadex-name-in-prose (#61)`
- [x] 6.3 Re-run `openspec validate --all` on the synced tree: `valid: true`
- [x] 6.4 Archive the change per the archive workflow; the archive commit is the one place `Closes #61` appears (AGENTS.md commit rules; design Migration Plan)
