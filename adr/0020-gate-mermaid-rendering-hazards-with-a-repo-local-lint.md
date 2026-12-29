# ADR-0020: Gate Mermaid rendering hazards with a repo-local lint

## Status

Accepted

## Date

2026-12-29

## Context and Problem Statement

Change documents carry Mermaid diagrams — 28 fenced blocks under `openspec/` today, all in `design.md` files — and nothing validates diagram syntax before review: `validate.yml` gates spec structure, the **documentation site** stages archived documents without rendering them, and GitHub renders at view time. The #91 planning round (PR #98) proved the seam: one parse-breaking semicolon and one version-fragile bare `#43` shipped in a `design.md` and were fixed only after the maintainer hit the render error. The failure classes are stable and few — semicolons in `sequenceDiagram` statement text (parse-breaking today, HTML entities' trailing `;` included); bare `#` in flowchart labels and sequence messages (latent and version-fragile; the `#35;` entity is the in-repo verified remedy for flowchart labels, but its trailing `;` is itself the separator hazard in sequence text); `<tag>`-like tokens in sequence messages (parsed but silently swallowed by the HTML sanitizer) — and authoring agents keep writing natural text like `(#N)` and `board #43` into diagrams, so the recurrence is structural, not accidental. The corpus already carries latent findings: 8 bare-`#` occurrences across 6 archived change documents and 2 in `docs/usage.md`. Enforcement must stay out of the kit: `validate.yml` ships to adopters (ADR-0005) whose repositories choose their own stacks, and a full Mermaid parse or render in CI is heavyweight, network-installed against the repo's grain, and blind to the fragile classes the current parser tolerates.

## Considered Options

- A repo-local stdlib-only lint (the `agent_pin_gate.py` pattern) carried by a new repo-local workflow running on every pull request and push to `main`, blocking on findings, with the latent corpus findings normalized in the landing change and a design-stage authoring rule in `openspec/config.yaml` as the front line
- An advisory reminder, the `kit-reminder.yml` pattern (rejected — wrong triggers: that line runs only on pull-request `opened`/`synchronize` with no push-to-`main` leg, is always-green by contract, and would leave the fragile classes permanently latent behind green annotations)
- Changed-files-only detection on the kit-reminder diff pattern (rejected — a heavier carrier, full-history checkout plus base/head plumbing, that protects less: the archive and `docs/` stay permanently fragile, and the corpus is small and stable enough to check whole)
- A full Mermaid parse or render in CI (rejected — out of scope per #99: heavyweight, network-installed, and blind to the version-fragile classes the current Mermaid parser tolerates; reconsidered only if a hazard class slips past the lint)
- Wiring the lint into the kit-owned `validate.yml` (rejected — it ships to adopters with their own stack choices, so the step fails there or ships as permanently-skipped dead weight, and the enforcement change would itself become kit-touching, requiring a **Kit release**)

## Decision Outcome

Chosen option: "a repo-local stdlib-only lint carried by a new repo-local workflow", because the hazard window is authoring-to-review: the blocking check belongs at the validation boundary, where every pull request and push to `main` runs it and a broken or fragile diagram fails loudly — each finding carrying file, block index, line number, matched text, hazard class, and a pasteable per-class fix — while the design-stage authoring rule catches hazards at authoring time and the gate is the backstop. The lint is repo-local **Maintainer toolchain** automation — a new `tools/` script (ADR-0006) and a new `.github/` workflow (ADR-0008's host-automation layer), never part of the **Workflow scaffolding** — scanning the whole markdown corpus, widened from `openspec/` to include `docs/` and `README.md` because 2 latent findings already live in `docs/usage.md`. The lint reports only — it never modifies the diagrams it checks — and the landing change normalizes the latent findings (flagged label or message text only, nothing else in the archived artifacts), so the gate is green from day one. It extends ADR-0010/ADR-0016's enforcement architecture with a fourth repo-local mechanism: a content lint beside the pin gate, the kit reminder, and the kit release gate.

### Consequences

- Good, because a broken or fragile diagram fails loudly at review time with a pasteable fix, instead of surfacing as a render error a maintainer discovers by eye, and the design-stage rule moves the catch to authoring time, before the gate is ever reached.
- Good, because the whole corpus stays honest — archived documents and `docs/` included — at zero marginal cost per change: the corpus is small, grows one change at a time, and future change documents arrive clean because the authoring rule linted them first.
- Bad, because the push-to-`main` leg catches rather than blocks: only the pull-request leg's required-check setting — GitHub-side policy, not visible in the tree — makes the gate merge-blocking.
- Bad, because the hazard taxonomy rides Mermaid 11's verified behavior and the region grammars are approximations of the parser: a renderer upgrade can move the broken-versus-fragile line, a slipped hazard class re-opens the full-parse question, and a false positive costs a region-grammar narrowing — the classes are version-labeled so both directions are diagnosable.
- Follow-up: future change documents carry diagrams that pass the lint by construction (this change's own planning artifacts dogfood it); the sequence-message remedy widens from rewording to the `#35;` entity if that form is ever render-verified in sequence text.
