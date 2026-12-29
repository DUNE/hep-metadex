## Context

Change documents carry Mermaid diagrams and nothing checks them: `validate.yml` gates spec structure, `docs.yml` builds the site but stages active change documents only after archive, and GitHub renders Mermaid at view time. The #91 planning round (PR #98) made the failure concrete — one parse-breaking semicolon and one fragile bare `#43` in a `design.md`, fixed on the planning branch after the maintainer hit the render error, both render-verified against Mermaid 11. A scan run for this design confirms the corpus state today: 28 fenced Mermaid blocks under `openspec/` (all in `design.md` files — 22 `flowchart`, 6 `sequenceDiagram`), carrying 8 latent bare-`#` occurrences across 6 archived change documents; plus 2 more in `docs/usage.md`, outside the issue's required v1 corpus; no live semicolon or angle-tag hazard remains. The archived diagrams are also staged on the **documentation site** as reference content — the built pages carry `mermaid`-classed markup with no renderer loaded, so nothing renders publicly today, but a future renderer would give archive hazards a public surface.

The recurrence is structural: authoring agents keep writing natural text like `(#N)` and `board #43` into diagram labels, and the verified `#35;` remedy (the #91 fix, in-repo) exists only for flowchart labels — in `sequenceDiagram` text an entity's trailing `;` is itself the parse-breaking separator, so the remedy set is genuinely per-class.

In-force ADRs that constrain this design (no supersession edges exist; all nineteen are in force): ADR-0003 (fenced-Gherkin spec deltas — the spec scenarios follow), ADR-0005 (host-conditional `.github/` automation — the carrier is repo-local, never shipped), ADR-0006 (Python/uv repo-local **Maintainer toolchain** — the tool is stdlib-only within it), ADR-0007 (docs site — the latent staged surface above), ADR-0008 (kit-layer routing — repo-local automation, no kit redistribution), ADR-0009/0010 (kit release discipline — not triggered: no kit-owned path changes), ADR-0011 (unified checkout pin — the carrier pins `actions/checkout@v7`), ADR-0016 (the validation-gate pattern this change extends), ADR-0019 (project-writing credential — not applicable: the workflow writes nothing, `contents: read` only, no secret).

Stakeholders: the maintainer and the CI pipeline acting for them (the gate's actor); future change authors and authoring agents (the design-stage rule's audience); **Workflow scaffolding** adopters (unaffected — nothing ships).

Container view — one repo-local tool, one repo-local carrier, three standing surfaces:

```mermaid
flowchart LR
    EV["pull request or push to main"]
    subgraph REPO["hep-metadex repository (repo-local, never shipped)"]
        WF[".github/workflows/mermaid-lint.yml<br/>blocking carrier at the unified checkout pin"]
        LINT["tools/mermaid_lint.py<br/>stdlib-only lint, report-only"]
        SUITE["tools/mermaid_lint_test.py<br/>run through the maintainer toolchain"]
        CFG["openspec/config.yaml<br/>design-stage authoring rule"]
        DOCS["docs/maintainer.md<br/>divergence-manifest row"]
    end
    CORPUS["markdown corpus<br/>openspec/ plus docs/ plus README.md<br/>every fenced Mermaid block"]
    RED["failing check at review time<br/>each finding: file, block, line, class, matched text, fix"]
    GREEN["green check<br/>the corpus carries no flagged hazard"]
    EV --> WF
    WF -->|"one step, preinstalled python3"| LINT
    LINT -->|"extracts and classifies"| CORPUS
    LINT -->|"findings"| RED
    LINT -->|"zero findings"| GREEN
    SUITE -.->|"verified before wiring"| LINT
    CFG -.->|"authoring-time backstop"| CORPUS
    LINT -.->|"recorded as repo-local automation"| DOCS
```

- Boundaries: everything is repo-local maintainer automation; nothing ships in the **Workflow scaffolding**, no kit copy-list path changes, and the workflow writes nothing anywhere — `contents: read`, no secret.
- Responsibilities: the carrier only triggers and runs the tool; the tool owns extraction, classification, and findings; the config rule is prompt-level guidance at authoring time; the divergence manifest records the artifacts.
- Key relationship: the gate is a backstop behind the design-stage rule — the rule catches hazards at authoring time, the gate catches whatever slips to review, and the corpus normalization makes the gate green from day one.
- Assumptions: the hazard taxonomy rides Mermaid 11's verified behavior (the #91 reproductions and render-verification); a renderer upgrade can move the broken-versus-fragile line and re-opens the classes, not the architecture.

## Goals / Non-Goals

**Goals:**

- Deterministic, offline detection of the three hazard classes across the repository's markdown corpus, with every finding carrying file, block index, line number, matched text, hazard class, and a pasteable per-class fix.
- A blocking validation-boundary gate — every pull request and push to `main` — so a broken or fragile diagram surfaces as a red check at review time instead of a render error in review.
- A green gate from day one: the latent bare-`#` findings in the corpus (8 archived, 2 in `docs/usage.md`) are normalized in this change, changing only the flagged label or message text.
- The design-stage authoring rule in `openspec/config.yaml`, so the gate is the backstop rather than the first line.
- Repo-local only: no kit copy-list path changes, no **Kit release**, no effect on adopters.

**Non-Goals:**

- A full Mermaid parse or render in CI (node + mermaid, or mermaid-cli with puppeteer) — out of scope per the issue; reconsidered only if a hazard class slips past the lint.
- Any change to the vendored, kit-owned `c4-diagrams` skill.
- A general Mermaid syntax checker — v1 is exactly the three named classes; additional hazard patterns (for example, unquoted labels containing parentheses) wait for evidence they occur.
- Modifying diagrams beyond the flagged label or message text; the lint reports only, and fixes land through the normal change flow.

## Decisions

### D1: Posture — blocking, the agent-pin-gate line, not advisory
The gate fails the check run when any finding is present. The issue's deliverable names the agent-pin-gate carrier pattern, and its trigger rule (every pull request and every push to `main`) matches the **Agent pin gate**'s events exactly; the **Kit reminder** advisory pattern cannot satisfy it — that workflow triggers only on `pull_request` `opened`/`synchronize`, has no push-to-`main` leg, and is advisory by spec (it MUST NOT render a failing status). The parse-breaking class justifies hard failure, and the latent classes justify no less: a warning-tier gate would run green-with-annotations on the fragile findings forever, which is the state the issue exists to end. Alternative rejected: the advisory line (wrong triggers, no blocking surface, and the annotation machinery would re-create the kit-reminder's always-green contract for hazards the issue wants caught).

### D2: Gate scope — the whole corpus, widened beyond `openspec/`, with normalization; not changed-files-only
The lint scans every fenced Mermaid block in markdown under `openspec/` (the issue's required v1 corpus) plus `docs/` and `README.md` — the widening the issue delegates, resolved yes on evidence: `docs/usage.md` carries 2 latent bare-`#` findings today, and a gate that runs green while known-latent hazards sit outside its corpus would contradict the change's own rationale ("the corpus is small enough to know completely"). The corpus is a path list in the tool, so widening or narrowing is a one-line change; `README.md` carries no blocks today and costs nothing to include. Scope choice also decides the archive question: the 8 latent findings in archived change documents are normalized to the `#35;` form in this change — flagged label or message text only, nothing else in the archived artifacts — so the gate is green from day one and future archived docs arrive clean because they were linted as active change documents first. Alternatives rejected: changed-files-only on the **Kit reminder** diff pattern (needs `fetch-depth: 0` and base/head plumbing — a heavier carrier for less protection; leaves the archive and `docs/` permanently fragile; and the steady-state objection to whole-corpus scope — a growing archive re-linted forever — is the desired property here, not a defect: the corpus is small, grows one change at a time, and a future hazard-class addition surfacing latent archive fragility is information, not noise).

### D3: Outcome semantics — uniform error, no warning tier
All three hazard classes carry the same semantics: a finding fails the run (exit 1); zero findings passes (exit 0). There is no per-class severity split in v1 — the semicolon class is parse-breaking today and the bare-`#` and `<tag>` classes are latent-but-version-fragile, and the difference between "broken" and "fragile" is a renderer version, not a severity the gate should model. The posture (D1) and the severity mapping cohere by construction: one posture, one severity. Alternative rejected: bare-`#` as warning-only (would redden nothing the issue wants caught and would spare the normalization — both contrary to the intent).

### D4: The tool — `tools/mermaid_lint.py`, the `agent_pin_gate.py` pattern, with an explicit-paths invocation surface
A standalone stdlib-only script: argparse CLI, user-facing error class, loud failure on unreadable inputs, PASS/FAIL verdict on stdout, exit 0/1, pasteable fix per finding. The invocation surface takes zero or more positional paths (files or directories); with no argument it scans the configured corpus root (the repository root, resolved like `agent_pin_gate.py`'s `repo` argument); with explicit paths it scans exactly those — the surface the design-stage authoring rule needs (check one artifact: `uv run tools/mermaid_lint.py openspec/changes/<change>/design.md`) and a future changed-files mode would reuse. Scanning a path outside the corpus is an error, not a silent empty scan. Alternatives rejected: a `--paths` flag (the positional form matches the house pattern); separate "lint one file" and "lint corpus" modes (one tool, one contract).

### D5: Detection grammar — fenced extraction, a two-kind taxonomy, and per-class region grammars with declared residue
Block extraction: fenced blocks opening with a ` ```mermaid ` line and closing at the next ` ``` ` fence, tracked with block index and absolute line numbers. Classification: the first non-blank, non-`%%`-comment line names the kind; the v1 taxonomy is `flowchart` and `sequenceDiagram`, the only kinds the corpus carries. A block of any other kind is never silently skipped — the run reports it as unchecked in the summary (checked-blocks and unchecked-blocks counts), without failing. Region grammars per class:
- **Semicolon class** — any non-`%%`-comment line of a `sequenceDiagram` block that contains `;`: `;` terminates whatever statement carries it (messages, notes, participant declarations, construct labels alike), so the class is bounded as the block's statement text, not message text alone. Entity forms (`&lt;`, `#35;`) inside sequence text are findings of this class, not exemptions.
- **Bare-`#` class** — in `flowchart` blocks, a `#` inside quoted node-label text (the `["…"]`, `("…")`, `{"…"}` shape) that is not already part of an entity form (`#…;`); in `sequenceDiagram` blocks, a `#` in message text (the `actor->>actor: text` line family) that is not already an entity form. Declared v1 residue, out of scope: edge labels (`|…|`), subgraph titles, unquoted label text, and every other diagram kind — widening any of these is an explicit recorded change, not silent drift.
- **`<tag>` class** — in `sequenceDiagram` message text, an angle-bracketed `<tag>`-like token other than the intentional `<br/>` and `<br>`, which are the allowlist; the HTML sanitizer silently swallows anything else angle-bracketed.
`%%` comment lines are excluded from all three classes — the #91 fix itself left an explanatory `%%` comment containing both the entity form and the words "a bare `#43`", and a comment is not diagram text. Alternatives rejected: a full Mermaid grammar (out of scope per the issue); scanning all line types uniformly (comments would false-positive).

### D6: Per-class remedy text — verified entity for flowchart labels, rewording for sequence text
The pasteable fix names the class remedy. Bare `#` in a flowchart label → replace with the `#35;` entity (verified in-repo: the #91 fix's `BOARD["Projects board #35;43<br/>(six new Public fields)"]`, render-verified). Bare `#` in a sequence message → reword to drop the `#` (for example `(#N)` → `(no. N)`): the entity form is unverified in sequence text and its trailing `;` is precisely the class-1 separator, so the entity would trade a latent failure for a parse-breaking one. Semicolon in sequence statement text → reword the text (no entity substitute exists that does not itself carry `;`). `<tag>` token in a sequence message → reword to plain text (the sanitizer swallows the token; entity forms trip the semicolon class). Alternative rejected: `#35;` as the universal remedy (unsafe in sequence text — the issue's own semicolon-class evidence). The verification baseline is Mermaid 11 (the #91 reproductions and render-verification); if `#35;` in sequence messages is ever render-verified, the remedy widens (Open Questions).

### D7: Unit tests — the `agent_pin_gate_test.py` structure
`tools/mermaid_lint_test.py`, stdlib `unittest` only, the module loaded by file path, scratch trees under the approved `/tmp/opencode` scratch area. Cases: each hazard class fires with file, block index, line, matched text, and fix present; the `#35;` entity in a flowchart label passes; an entity form inside sequence text is flagged as the semicolon class; `%%` comments containing hazards pass; `<br/>` and `<br>` pass while other `<tag>` tokens fail; an unclassifiable block is reported unchecked without failing; the taxonomy routes flowchart and sequence blocks to the right region checks; declared residue (edge labels, subgraph titles) does not fire; the explicit-paths surface scans exactly the named paths; a path outside the corpus fails loudly; exit codes are 0 and 1; PASS output names the scanned and unchecked counts. The suite runs in the **Maintainer toolchain** via the standing discovery invocation; CI runs the lint itself, not the suite.

### D8: The carrier — `.github/workflows/mermaid-lint.yml`, the `agent-pin-gate.yml` pattern
Workflow name "Mermaid lint"; triggers `pull_request:`, `push: branches: [main]`, and `workflow_dispatch:`; `permissions: contents: read`; `actions/checkout@v7` (the ADR-0011 unified pin), shallow by default — the lint scans the working tree, not history; one run step invoking `python3 tools/mermaid_lint.py` (stdlib-only, so the runner's preinstalled `python3` suffices — no uv setup, no Actions beyond the checkout); the DUNE-policy header comment the pattern carries. Alternatives rejected: a step in kit-owned `validate.yml` (ADR-0005 ships that workflow to adopters; a repo-local script step would break there or ship dead weight, and either way kit paths change and a **Kit release** follows); a job in `kit-reminder.yml` (advisory by spec, wrong triggers).

### D9: The config rule names the tool directly
`openspec/config.yaml`'s `rules: design:` list gains an entry requiring any design artifact that carries Mermaid diagrams to pass the lint at authoring time, naming the tool and its invocation (`uv run tools/mermaid_lint.py <artifact>`), zero findings before the design stage completes. Naming the tool beats a generic "must pass the repo lint": the rule's audience is an authoring agent, and prompt-level guidance works when it carries the concrete command rather than a lookup step. The testable surface is the rule's presence and wording in the config file; the authoring-time effect is guidance, not machinery. The config is the designated customization point (`never-touch` in the manifest), and its divergence-manifest row already exists.

### D10: Normalization lands in this change, flagged text only
The 8 archived findings and the 2 `docs/usage.md` findings are normalized in this change — flowchart-label `#` to the `#35;` entity, sequence-message `#` to reworded text — changing only the flagged label or message text (archived artifacts) or the equivalent label text (`docs/usage.md`, a living document under the same discipline). The edits land before or with the carrier wiring so the gate is green from its first run on any branch. The archived-document edits are content-only: no frontmatter, no headings, no surrounding prose, no diagram structure.

### D11: Maintainer docs, divergence manifest, glossary — the standing conventions
`docs/maintainer.md` gains the divergence-manifest row for `.github/workflows/mermaid-lint.yml` plus `tools/mermaid_lint.py` as repo-local maintainer automation that never ships (the `agent-pin-gate.yml`/`tools/agent_pin_gate.py` row pattern), and a Repository Configuration bullet recording what the lint checks, where it runs, and what a failure means. `glossary/technical.md` gains the term **Mermaid lint gate** during implementation — the standing convention for new terms. No harness or kit-owned documentation changes: the c4-diagrams skill is untouched, and the design-stage rule lives in the repo-local config.

## Risks / Trade-offs

- [The push-to-`main` leg catches rather than blocks; the pull-request leg is the blocking surface, and its force depends on required-check settings that live in GitHub, not the tree] -> the gate runs on both events per the issue's rule; the failing pull-request status is the review-time signal, and the design-stage rule (D9) front-loads catching to authoring time.
- [The region grammars are approximations of Mermaid's parser — a hazard could slip past, or a benign construct could false-positive] -> the classes and residue are declared (D5) so slips are diagnosable; the unit suite pins the grammar; a slipped class re-opens the full-parse question the issue scopes out, and a false positive is fixed by narrowing a region grammar — a one-line, spec-visible change.
- [Whole-corpus scope re-lints a growing archive forever; a future hazard-class addition can redden untouched archived documents] -> accepted deliberately (D2): the corpus is small and grows one change at a time; surfacing latent archive fragility is the gate doing its job, and the flagged-text-only normalization rule keeps any cleanup minimal.
- [Findings in kit-owned files (for example a future `docs/harnesses/` diagram) cannot be fixed repo-locally without a kit release] -> the lint reports only; a finding in a kit-owned file routes through the kit release discipline, exactly as any other kit-content change would — the gate does not create the constraint, it surfaces it.
- [The hazard taxonomy rides Mermaid 11's verified behavior; a renderer upgrade can move the broken-versus-fragile line] -> the baseline is recorded (D6); the classes are version-labeled in the maintainer-docs bullet, and a renderer upgrade re-opens the classes (re-verification), not the architecture.
- [Normalizing archived documents edits historical artifacts] -> the constraint is absolute and spec-carried: flagged label or message text only; the archived agent-pin-gate and enhancement-factor docs demonstrate the repo already accepts minimal archive corrections when they are recorded and reviewed.
- [No Python-in-CI precedent exists, and the runner's preinstalled `python3` floats] -> the lint is stdlib-only and uses no version-sensitive features, so any supported runner Python runs it; the unit tests stay in the pinned uv toolchain (D7).

## Migration Plan

Apply in order: the lint tool and its unit tests first (test-driven per the apply guidance, the spec scenarios as the acceptance frame), then the normalization edits (8 archived findings, 2 `docs/usage.md` findings — the lint must pass on the tree before the carrier exists), then the carrier workflow, then the config rule, then the maintainer-docs bullet, the divergence-manifest row, and the glossary term. The gate passes on the current tree the moment normalization lands, so wiring it cannot redden existing branches; the change's own planning artifacts dogfood it — this design's diagram carries no `#`, `;`, or angle-bracket token. Rollback is reverting the change's commits; no adopter action, no kit-release coordination, no migration for **Experiment repositories**. No in-force ADR is superseded; the adr step records a new ADR extending the ADR-0010/ADR-0016 enforcement architecture with a content lint at the validation boundary.

## Open Questions

- Exact wording of the config rule, the maintainer-docs bullet, and the divergence-manifest row — tasks-phase detail; no open behavior question.
- Whether the `#35;` entity is render-safe in `sequenceDiagram` message text — unverified; v1's sequence-message remedy is rewording (D6), and a render verification would widen it. Not blocking: the remedy text is a finding message, not a code path.
- The validator's strict mode remains unusable for fenced scenarios (the ADR-0003 known issue); this change adds fenced scenarios in the same accepted style.
- No in-force ADR is revisited.
