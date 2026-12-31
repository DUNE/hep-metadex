# Docs Style Guide Specification

## Purpose
Defines the repository's **docs style guide** — the governed rule set for how pages under `docs/` are written, landed at `docs/style-guide.md` as observable, review-checkable rules each carrying a one-line rationale and a bad/good example — the guide's scope and discipline boundaries, the inertness of its hazard-shaped examples, the pointer wiring that makes docs-writing **agent harnesses** and human contributors reference it from the repository's entry documents, the divergence-manifest row that carries the pointer across template syncs, the site navigation entry that publishes it in the Maintainers section, and the glossary entry that names it.

## Requirements

### Requirement: The docs style guide artifact
The repository SHALL carry a **docs style guide** at `docs/style-guide.md` whose enumerated rule list is the source of truth for how pages under `docs/` are written: every rule an observable, review-checkable prescription — never an aspiration — each carrying a one-line rationale and a bad/good example. The rule set this change lands is the 2026-12-23 readability audit's, recorded in the docs-readability series issues (#100–#105) and issue #106's intent material; the guide's own enumerated list, not any count of rules, is what future changes consult and evolve.

#### Scenario: A reader opens the guide and finds the rule set

```gherkin
Given the repository as delivered by this change
When a reader opens docs/style-guide.md
Then the guide states its rules as observable prescriptions
And each rule carries a one-line rationale and a bad/good example
```

#### Scenario: A reviewer checks a page edit against the guide

```gherkin
Given a docs page edit under review
When the reviewer checks the edit against the guide's rules
Then each rule yields a checkable verdict for the edited page
```

#### Scenario: The guide's enumerated list is the rule set's source of truth

```gherkin
Given the guide's enumerated rule list
When a rule is added to or revised in the guide
Then the added or revised rule governs docs pages without any other artifact changing
```

### Requirement: Guide scope and discipline boundaries
The guide SHALL govern every page under `docs/` — repo-local and kit-owned alike — and SHALL name the README, the ADRs, the capability specs, and the glossary as outside its lane, keeping their established disciplines. The guide SHALL reference the neighboring disciplines — glossary terminology (use-when/avoid, first-use linking), the **Mermaid lint gate**'s hazard classes, the strict docs build, and the **kit release** discipline for kit-owned pages — without restating their rules.

#### Scenario: Kit-owned pages are governed alike

```gherkin
Given the kit-owned docs pages docs/intent-prompt-guidelines.md and docs/harnesses/opencode.md
When the guide's scope is consulted
Then the guide governs them as it does the repo-local pages
And the guide points kit-owned edits at the kit release discipline rather than restating it
```

#### Scenario: Neighboring disciplines are referenced, not duplicated

```gherkin
Given a reader of the guide who needs the terminology or the diagram-hazard rules
When the reader follows the guide's references
Then the guide points at the glossary and the Mermaid lint gate
And the guide restates neither discipline's rules
```

#### Scenario: Out-of-lane artifacts keep their own disciplines

```gherkin
Given the README, the ADRs, the capability specs, and the glossary
When the guide's scope is consulted
Then the guide names each as governed by its own established discipline
```

### Requirement: Inert examples
The guide's bad/good examples SHALL stay inert where their content is itself a rendering or validation hazard: Mermaid-hazard text SHALL NOT ride a live fenced Mermaid block, and link- or footnote-shaped example markup SHALL NOT resolve as a real link, anchor, or footnote — hazard-shaped examples ride prose or fenced text blocks, so the **Mermaid lint gate** and the strict link-validation gate stay green over the guide.

#### Scenario: A diagram-rule bad example does not trip the Mermaid lint

```gherkin
Given the guide's diagram rule carrying a bad example of a Mermaid rendering hazard
When the Mermaid lint gate scans the docs tree
Then the example rides no live Mermaid block
And the lint reports no finding for the guide
```

#### Scenario: A citation-rule bad example does not fail the strict build

```gherkin
Given the guide's citation rule carrying a bad example with link- or footnote-shaped markup
When the strict docs build runs
Then the example's markup does not resolve as a real link, anchor, or footnote
And the build succeeds with zero invalid links and zero invalid anchors
```

### Requirement: Agent and contributor pointers
`AGENTS.md` SHALL carry an explicit pointer directing docs-writing **agent harnesses** to the guide, `CONTRIBUTING.md` SHALL carry a "Documentation Style" section pointing contributors and reviewers at it, and the `AGENTS.md` divergence-manifest row in `docs/maintainer.md` SHALL name the style-guide pointer among the pointers its remedy covers. The pointers SHALL be discoverable from `AGENTS.md` and `CONTRIBUTING.md` without opening the **documentation site**, and the repository MUST NOT add a new authoring skill — agent guidance flows through the pointer.

#### Scenario: An agent session finds the guide from AGENTS.md

```gherkin
Given an agent session that has read AGENTS.md
When the session writes or edits a docs page
Then AGENTS.md directs it to follow docs/style-guide.md
And no authoring skill beyond the existing kit is involved
```

#### Scenario: A contributor finds the guide from the contribution policy

```gherkin
Given the Documentation Style section of CONTRIBUTING.md
When a contributor prepares to write or review a docs page
Then the section points them to docs/style-guide.md
```

#### Scenario: The divergence manifest covers the pointer

```gherkin
Given the AGENTS.md row of the divergence manifest in docs/maintainer.md
When a template sync is reconciled
Then the row names the style-guide pointer among the pointers to re-apply
```

### Requirement: Site publication of the guide
The committed `zensical.toml` navigation SHALL carry the guide as a titled entry — "Docs Style Guide" — in the Maintainers section, the title living in configuration so the page requires no front-matter, and the page and its navigation entry SHALL survive the strict docs build.

#### Scenario: The guide is reachable through the Maintainers section

```gherkin
Given the guide at docs/style-guide.md and the committed zensical.toml navigation
When the site build completes
Then the Maintainers section presents the guide as a titled entry
And the entry's title, Docs Style Guide, comes from configuration
```

#### Scenario: The guide's page survives the strict build

```gherkin
Given the guide's page and its navigation entry
When the strict docs build runs
Then the build succeeds with zero invalid links and zero invalid anchors
And the guide's page carries no front-matter for navigation
```

### Requirement: Docs style guide glossed
`glossary/technical.md` SHALL carry a **docs style guide** entry with a definition, a use-when, and an avoid column.

#### Scenario: A reader finds the term glossed

```gherkin
Given the glossary as delivered by this change
When a reader encounters docs style guide in AGENTS.md, CONTRIBUTING.md, or the guide itself
Then glossary/technical.md defines the term with use-when and avoid guidance
```
