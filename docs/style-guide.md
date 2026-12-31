# Docs Style Guide

This page tells you how to write and edit the documentation pages under `docs/`, so the readability the docs have reached survives every future edit. It carries the rule set the 2026-12-23 readability audit produced: each rule is an observable prescription a reviewer can check, with the reason it exists and a bad and a good example. This enumerated list is the rule set's source of truth — a rule added or revised here governs the docs pages with no other artifact changing.

## Scope

The guide governs every page under `docs/`, repo-local and kit-owned alike: an edit to a kit-owned page (`docs/intent-prompt-guidelines.md`, `docs/harnesses/`) follows these rules too, and separately rides the [kit release](../glossary/technical.md) discipline every kit-owned edit already carries. The guide governs how pages are written and presented, not what they claim — meaning, scope, and mechanisms belong to each page's own change.

## The rules

### Rule 1: Warnings render as admonitions

A genuine warning, caution, or note renders as an admonition, never as a bold paragraph a scanning reader skips. An admonition that marks nothing a reader could act on is a defect, not emphasis.

*Why: readers scanning for what bites them find signal by shape, not by reading every paragraph.*

**Bad:**

```text
**Warning:** the `store:` line is deliberately absent and must stay absent.
```

**Good:**

```text
!!! warning "The store line stays absent"
    The `store:` line is deliberately absent, and it must stay absent.
```

### Rule 2: Verdicts lead their paragraphs

A paragraph's point lands in its first sentence; evidence, caveats, and provenance follow it. A reader who reads only the first sentence of every paragraph carries away the page's claims.

*Why: a verdict buried mid-paragraph is a verdict the scanning reader never meets.*

**Bad:**

```text
Although the audit examined every docs page, and although each fix was
verified against the built site before landing, the readability gains
decay with the next page written without a carried rule set.
```

**Good:**

```text
The readability gains decay with the next page written without a carried
rule set. The audit examined every docs page; each fix was verified
against the built site before landing.
```

### Rule 3: Pages open plainly before terms of art

A page's opening paragraph is written in words a physicist already has: one plain grounding sentence before any term of art, glossary link, or acronym.

*Why: a first-time reader needs footing before vocabulary; an opening that demands glossary hops loses them.*

**Bad:**

```text
A [store reference](../glossary/technical.md) injects the
[spec index](../glossary/technical.md) whose
[common capability](../glossary/domain.md) rows drive
[change-time work](../glossary/domain.md).
```

**Good:**

```text
An experiment repository connects to this store with one line of
configuration. That connection — a store reference — brings the store's
published specs into every change workflow.
```

### Rule 4: Citations move out of sentences

ADR and issue citations never interrupt a sentence's own clauses: they ride footnotes or sentence-trailing references. Every citation survives the move — moved, never dropped.

*Why: a clause-stacked sentence with a mid-sentence citation chain makes the reader assemble the sentence and its provenance at once.*

**Bad:**

```text
The validation gate (established by ADR-0003, distributed by ADR-0005,
and standardized with the issue form) fails the build on any invalid
artifact.
```

**Good:**

```text
The validation gate fails the build on any invalid artifact.[^gate]

[^gate]: ADR-0003 established the gate; ADR-0005 distributed its
    workflow; the issue form standardized what feeds it.
```

### Rule 5: Table cells carry one fact, with provenance footnoted

Each table cell holds its fact — the divergence, the value, the answer — and nothing else. Provenance (ADRs, issues, distribution mechanisms) moves to footnotes or trailing references below the table.

*Why: a cell packing what diverged, why, and how it distributes forces three reads per row; one fact per cell lets the row be scanned.*

**Bad:**

```text
| `.github/workflows/validate.yml` | Spec-validation CI added (the
template ships none); distributed with the workflow scaffolding
(ADR-0005); gates `openspec validate` on `valid: true` (ADR-0003) |
```

**Good:**

```text
| `.github/workflows/validate.yml` | Spec-validation CI, distributed
with the workflow scaffolding[^validate-ci] |

[^validate-ci]: ADR-0005 distributes the workflow; ADR-0003 fixes the
    gate.
```

### Rule 6: Inherently-visual structures get diagrams

Where the content is a span, a flow, or a state — anything the reader would otherwise assemble mentally — the page carries a fenced Mermaid diagram beside the prose or table. The prose and tables stay the source of truth: on any conflict the text wins and the diagram is a defect. A new diagram avoids the [Mermaid lint gate](../glossary/technical.md)'s hazard classes and is verified in the built site.

*Why: structure is seen before it is read; the docs' existing diagrams are their pages' best moments.*

**Bad:**

```text
- First the maintainer bumps the version in the same change.
- Then the release workflow cuts the release when the change merges.
- An advisory check flags kit-path changes without a bump at review time.
- At archive time a gate refuses until the release contains the change.
```

**Good:**

```mermaid
flowchart LR
    A["Bump with the change"] --> B["Release cuts on merge"]
    B --> C["Archive gate checks containment"]
    R["Advisory reminder at review time"] -.-> A
```

### Rule 7: Term lists become definition lists

A list whose items are term-and-definition pairs renders as a definition list, not as bullets repeating a name-and-colon pattern.

*Why: bullets bury the pair structure; a definition list renders each term as its own entry.*

**Bad:**

```text
- **Kit release**: a versioned bundle of the workflow scaffolding,
  published as a GitHub release.
- **Kit reminder**: an advisory CI check that flags kit-path changes
  without a version bump.
```

**Good:**

```text
Kit release
: A versioned bundle of the workflow scaffolding, published as a GitHub
  release.

Kit reminder
: An advisory CI check that flags kit-path changes without a version
  bump.
```

### Rule 8: Heading case is consistent

Every heading on a page follows one case convention, held across all heading levels. A page that mixes conventions carries a defect; normalize to the page's dominant convention.

*Why: mixed heading case reads as mixed authorship and breaks the scan for structure.*

**Bad:**

```text
## Writing Issues
## Worked examples
## Repo-specific notes
## Template
```

**Good:**

```text
## Writing Issues
## Worked Examples
## Repo-Specific Notes
## Template
```

## Outside this guide's lane

The README, the ADRs under `adr/`, the capability specs under `openspec/specs/`, and the glossary follow their own established disciplines — the ADR format, the spec formats with their fenced scenarios, and the glossary's term tables — and this guide does not reach them. Vocabulary in particular stays the glossary's lane: use existing terms per their use-when and avoid guidance, and link a term on its first use in a document (see the Glossary Discipline section of [CONTRIBUTING.md](../CONTRIBUTING.md)).

## Neighboring disciplines

The rules above compose with disciplines that already exist; this guide references them and never restates them.

Glossary terminology
: Terms live in [glossary/domain.md](../glossary/domain.md) and [glossary/technical.md](../glossary/technical.md) with use-when and avoid guidance; link a term on its first use ([CONTRIBUTING.md](../CONTRIBUTING.md)).

Mermaid hazards
: The [Mermaid lint gate](../glossary/technical.md) names the hazard classes new diagrams must avoid; it scans every fenced Mermaid block in the repository.

The strict build
: `uv run tools/docs_site.py build` gates every change with zero invalid links and zero invalid anchors; keep every link and anchor resolvable.

Kit-owned pages
: Edits to `docs/intent-prompt-guidelines.md` and `docs/harnesses/` propagate to every adopter and ride the [kit release](../glossary/technical.md) discipline — version bump plus changelog entry in the same change ([maintainer.md](maintainer.md)).
