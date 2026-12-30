## Context

The repository's prose names the project by its repo slug everywhere: a 2026-12-04 survey found 166 slug-matching lines across 28 non-archived markdown files (gitignored `site/` and `.site-src/` excluded), and the project name "HEP Metadex" appears nowhere. This change renames the prose while every functional identifier keeps the slug byte-for-byte; it is presentational end to end — no runtime code path changes.

Verified pipeline facts the design rests on:

- The `site_name` value in `zensical.toml` is opaque to the staging pipeline: every `tools/docs_site_test.py` assertion on it round-trips a self-contained fixture, never the committed config, so the brand string moves without touching site machinery.
- `docs/` builds in place and `glossary/`, `adr/`, `openspec/specs/`, and `openspec/changes/archive/` stage into the site's Reference section (ADR-0014), so the rename is reader-visible site-wide with no site-side edits.
- No in-repo link targets a `#hep-metadex` anchor, and both GitHub and Zensical slug rules lowercase "HEP Metadex" to the same `hep-metadex` anchor — renamed headings cannot break links; the strict build validates anchors regardless.
- No archived delta spec has ever carried a `## Purpose` section: main-spec `## Purpose` lines are maintained at sync/archive time, outside the delta vocabulary.
- The changelog has no Unreleased section: a kit-altering change bumps the version and lands its entry in the same change (ADR-0009), and the archive-phase **Kit release gate** refuses archive until a published release contains the change's kit edits (ADR-0010).

All sixteen repository ADRs are in force (none supersedes another); the constraining set is ADR-0007/0013/0014 (site build, config-only reader experience, reference staging), ADR-0008 (conventions route to kit layers), ADR-0009/0010/0012 (versioned kit releases, release discipline, command assets), and ADR-0003 (fenced-Gherkin validation gate — the validator's scenario-shape warnings on fenced Gherkin are the accepted known issue, identical for every existing spec).

Stakeholders: HSF evaluators and adopter maintainers (read one project name across README, site, and reference mirror), **experiment repositories** (consume the renamed kit file through the v1.2.2 release), and maintainers (own the release discipline this change must satisfy).

```mermaid
flowchart TD
    corpus["Non-archived markdown corpus<br/>166 slug-matching lines / 28 files<br/>50 prose renamed, 93 identifiers kept, 23 adjudicated"] --> site["Documentation site<br/>docs/ in place + staged reference roots (ADR-0014)"]
    chrome["Site chrome<br/>zensical.toml site_name + header comment<br/>tools/docs_site.py docstring"] --> site
    cmd["Kit-owned Bootstrap command source<br/>hep-metadex-bootstrap.md prose renamed"] --> bump[".metadex-kit 1.2.1 -> 1.2.2<br/>+ CHANGELOG [1.2.2] Fixed entry (#35;61)"]
    site --> readers["HSF evaluators, adopter maintainers"]
    bump -->|"PR merge to main, human review gate"| rel["Release workflow cuts v1.2.2<br/>bundle + standalone command asset<br/>same filename, new checksum"]
    rel --> adopters["Experiment repositories<br/>next scaffolding sync"]
    deltas["Delta specs<br/>docs-site, store-identity, bootstrap-command"] --> archive["Archive phase<br/>after v1.2.2 is published (Kit release gate)"]
    archive --> mainspecs["Main specs updated by sync<br/>+ store-identity Purpose line renamed"]
```

- Boundaries: the rename touches three surfaces — the markdown corpus, the site chrome (config-only lane, ADR-0013), and one kit-owned source file; the delta specs stay in the specs zone until archive.
- The kit-owned file is the only edit that reaches adopters; it flows exclusively through the release channel, so the version bump rides in the same change.
- Main specs change only at archive: sync applies the three MODIFIED requirements, and the store-identity Purpose line is renamed in the same archive unit because deltas cannot express Purpose edits.
- Assumption: the survey's classification holds at apply time; the audit re-derives counts from the working tree rather than trusting the issue's table.

## Goals / Non-Goals

**Goals:**
- Every prose mention of the project reads "HEP Metadex" across README, `docs/`, `glossary/`, accepted ADRs, the changelog header, and the kit-owned command source, with each ADR's Status, Date, options, outcome, and consequences untouched apart from brand rendering.
- Every identifier keeps `hep-metadex` byte-for-byte: URLs, the **org-neutral** store id, CLI flag values, config values, file paths, command names, asset filenames, the pyproject name, the `hep-metadex-*` namespace, quoted CLI/doctor output.
- Site chrome follows the brand through ADR-0013's config-only lane; URLs keep the slug.
- Kit discipline satisfied end to end: bump to 1.2.2, "Fixed" changelog entry, published release before archive.
- An execution that is mechanically verifiable — the adjudication is a rule, not a line-by-line memory exercise.

**Non-Goals:**
- Renaming any identifier: the repository, the store id, command names, asset filenames, the `hep-metadex-*` namespace, the pyproject name, any URL.
- Non-markdown branding beyond the three named edits (`site_name` + header comment, the docstring line, the kit version file): favicon/logo avatar URLs, `KIT-MANIFEST.yaml`, `openspec/config.yaml`, `.github/**`, and all code including `tools/docs_site_test.py` fixtures stay untouched.
- `openspec/changes/archive/**` and generated site output (`site/`, `.site-src/`).
- Historical CHANGELOG entries beyond the header sentence; past entries' slug mentions are identifiers.
- New glossary terms; scaffolding an acceptance runner (stays parked with #20 per ADR-0006).

## Decisions

### D1: A three-tier per-line adjudication rule, applied top-down
For each occurrence of `hep-metadex` in scope: (1) **identifier syntax keeps** — if it sits in a URL, a backticked or fenced value, a CLI flag value, a config value, a file path, a command or asset name, the `hep-metadex-*` namespace, quoted CLI/doctor output, or the pyproject name, it stays byte-for-byte. (2) **identity context keeps** — if it names a machine artifact by id (the store registration, a doctor reference, "the hep-metadex OpenSpec store" in spec Given/Then setup steps, literal-content Mermaid labels such as `ROOT["hep-metadex/"]`), it stays. (3) **everything else renames** — narrative prose names the project: headings, sentences, table prose, list items, requirement bodies ("The HEP Metadex repository SHALL…"), Mermaid display labels (`HM["HEP Metadex — the OpenSpec Store"]`), and comments inside fenced config examples — with embedded identifier values inside a renamed span keeping the slug (the prose around `--store hep-metadex` renames; the flag does not). Two phrasing rules follow: "the hep-metadex store id" becomes "the HEP Metadex store id" (the id value stays `hep-metadex`), and `docs/hsf-affiliation.md`'s "suitable name" row presents "HEP Metadex" as the project name — a high-energy physics metadata management reference, deliberately **org-neutral** — with the repo slug noted as the identifier that survives a hosting move. Rejected: a fixed line-number allowlist (rots on any edit; the corpus is alive) and a regex-only split (cannot distinguish identity contexts from prose with identical surface syntax — exactly the 23 judgment calls).

### D2: Edit timing splits at the OpenSpec boundary
Apply-phase edits cover the 19 non-`openspec/` markdown files (README, CHANGELOG header, five `docs/` pages, both glossary files, nine ADR records, the kit-owned command source) plus the three non-markdown files (`zensical.toml`, the `tools/docs_site.py` docstring, `.metadex-kit`). The three main specs (`openspec/specs/**`) change only at archive: sync applies the delta's MODIFIED requirements, and the store-identity `## Purpose` line is renamed in the same archive unit by hand — no archived delta has ever carried a Purpose section, so the delta vocabulary cannot express it. Rejected: editing main specs during apply (breaks the delta mechanism — sync would conflict or no-op, and main specs would diverge from the change that authorizes their edit).

### D3: One patch bump, one release, gated archive
The kit-owned file's prose rename rides a single patch bump: `.metadex-kit` 1.2.1 → 1.2.2 and a `CHANGELOG.md` "Fixed" entry referencing (#61), both landed in this change (settled with the user: the rename fixes a naming inconsistency in kit-shipped prose, mirroring the 1.0.1 content-fix precedent). The bump merge to `main` cuts v1.2.2 automatically — bundle plus the standalone `hep-metadex-bootstrap.md` asset derived from the same renamed source, same filename, new checksum (ADR-0012) — and the **Kit release gate** (`uv run tools/kit_release_gate.py 61`) refuses archive until that release is published. Rejected: a minor bump under "Changed" (no functionality changes); a separate release-only change (violates the bump-in-the-same-change rule); a second bump for any remedy (ADR-0010: never a second bump, which would scope the release wrong).

### D4: Site chrome through the config-only lane, nothing else
`site_name` becomes "HEP Metadex" with the `zensical.toml` header comment updated to match, and the `tools/docs_site.py` module docstring's first line follows; `site_url` and `repo_url` keep the slug as URLs. The value is opaque to the staging pipeline and its tests, so no machinery, fixture, or URL moves. Rejected: touching favicon/logo avatar URLs or any theme asset (out of the issue's edit set; the avatars are DUNE branding, not project naming).

### D5: Verification is check-first and mechanical, not narrative review
Because the acceptance suite stays unscaffolded (#20 per ADR-0006), this change's red-green loop is doc-lint-shaped, run before and after the renames: (1) a classification audit that re-surveys the working tree, expects exactly the D1 rename set to have changed, and asserts the identifier patterns still match byte-for-byte (`--store hep-metadex`, `id: hep-metadex`, `github.com/DUNE/hep-metadex`, `hep-metadex-bootstrap`, the `hep-metadex-*` namespace, tag URLs); (2) `openspec validate` on the change and specs gating on `valid: true` non-strict (ADR-0003); (3) the strict Zensical build through `tools/docs_site.py` proving zero invalid links and anchors across the renamed, staged site; (4) the **Kit release gate** at archive. Rejected: scaffolding a runner for this change (out of scope; #20's charter owns it), and trusting the issue's survey table instead of re-deriving counts (a line moved since 2026-12-04 would silently shift the expected set).

### D6: Zone discipline follows spec-as-source
The specs-zone artifacts (proposal, delta specs, and later design/adr/tasks) commit before code-zone edits begin; the prose renames, chrome edits, and kit bump are code-zone work committed separately; `tasks.md` is zone-neutral and updates alongside either. The archive unit (sync + Purpose line) is specs-zone work on `main`.

### D7: No new glossary terms
The rename reuses existing vocabulary; the five glossary prose lines rename in place like any other prose. Rejected: a "HEP Metadex" glossary row — the project name is a proper noun, not a reusable term, and the issue's deliverables close with "nothing else".

## Risks / Trade-offs

- [An over-eager rename touches an identifier] -> the audit's identifier-pattern assertions fail loudly; review the diff file-by-file against the D1 tiers.
- [A prose slug survives the rename] -> the post-apply survey must return only tier-1 and tier-2 occurrences; any residual hit is a miss by construction.
- [Anchor drift from renamed headings] -> no in-repo link targets a `#hep-metadex` anchor and both slug rules lowercase identically; the strict build validates every anchor regardless.
- [Staged site copies carry renamed ADR and spec text] -> intended: the mirror is the reader-visible point (ADR-0014); the strict build gates the enlarged site.
- [v1.2.2 publishes before archive completes; a later revert leaves the renamed asset released] -> a revert is a new change with its own bump (ADR-0009/0010 discipline); never a second bump inside this change.
- [A judgment call drifts from the issue's leans] -> every adjudicated line lands in the tasks' verification list; discrepancies surface at review rather than in the archive.
- [Validator warnings read as failure] -> the fenced-Gherkin scenario-shape warnings are the accepted known issue (ADR-0003), identical for every existing spec; the gate is `valid: true`.

## Migration Plan

Apply in order: (1) commit the specs-zone planning artifacts (zone rules); (2) code-zone, file-by-file per D1: README, `docs/` pages, glossary, ADRs, CHANGELOG header sentence, the kit-owned command source, then the site chrome (`zensical.toml`, docstring), then the kit bump (`.metadex-kit` 1.2.2 + the `[1.2.2]` "Fixed" entry); (3) run the D5 verification battery and keep it green; (4) open the implementation PR, present it at the **human review gate** — link, checks, summary — and merge only on explicit approval; the release cuts automatically on merge; (5) run the **Kit release gate**, then archive: sync applies the three deltas to the main specs, the store-identity Purpose line renames in the same archive unit, and the archive commit carries `Closes #61`. Rollback before merge is reverting the branch; after release, a revert is a new change with its own bump — no adopter action either way, and identifiers never moved.

## Open Questions

- No in-force ADR is revisited; the adr stage records a new ADR (no supersession) capturing the naming policy — prose renders the project name "HEP Metadex", identifiers keep the slug — so future changes inherit the rule without re-deriving it.
- Acceptance-runner wiring for the fenced scenarios stays parked with #20 (ADR-0006/ADR-0014 follow-up); this change's scenarios follow the accepted fenced style with pending automation.
- The validator's strict mode remains unusable for fenced scenarios (ADR-0003 known issue); the deltas add nothing outside that accepted shape.
