# Mermaid Lint Gate Specification

## Purpose
Defines the repo-local **Mermaid lint gate** — the stdlib-only, report-only check that flags Mermaid rendering hazards in the repository's markdown corpus (`openspec/`, `docs/`, `README.md`), the blocking validation-boundary wiring that runs it on every pull request and push to `main`, the design-stage authoring rule that makes the gate a backstop, the one-time normalization of latent corpus findings that keeps it green from day one, and the maintainer-guide documentation that records the gate.

## Requirements

### Requirement: Repo-local lint over the markdown corpus
The repository SHALL carry a repo-local **Mermaid lint gate** — a stdlib-only check in the **Maintainer toolchain**, never part of the **Workflow scaffolding** — that extracts every fenced Mermaid block from markdown under `openspec/`, `docs/`, and `README.md`, requiring no network, node, or browser. The lint SHALL classify each block by its first non-blank, non-comment statement against a v1 taxonomy of `flowchart` and `sequenceDiagram`, the only kinds the corpus carries; a block of any other kind SHALL be reported as unchecked in the run summary — never silently skipped — without failing the run on that count alone. The lint's invocation surface SHALL accept explicit paths (a file or a directory) and scan exactly those, and SHALL fail loudly when a named path lies outside the corpus, never treating it as an empty scan.

#### Scenario: Every fenced block in the corpus is extracted

```gherkin
Given markdown carrying fenced Mermaid blocks under openspec/, docs/, and README.md
When the lint runs with no path arguments
Then it extracts every fenced Mermaid block from all three corpus surfaces
```

#### Scenario: A block of an unclassified kind is reported unchecked, not skipped

```gherkin
Given a fenced Mermaid block whose first statement names a diagram kind outside the v1 taxonomy
When the lint runs
Then the run summary reports the block as unchecked
And the run does not fail on the unchecked block alone
```

#### Scenario: Explicit paths scan exactly the named artifact

```gherkin
Given a change's design.md carrying a Mermaid block and other corpus files carrying more
When the lint runs with that design.md as its path argument
Then it scans exactly that file and nothing else
```

#### Scenario: A path outside the corpus fails loudly

```gherkin
Given a path argument that lies outside the corpus surfaces
When the lint runs
Then it fails loudly rather than scanning nothing in silence
```

### Requirement: The lint flags three Mermaid hazard classes
The lint SHALL flag three hazard classes. The semicolon class: a `;` in any non-comment statement line of a `sequenceDiagram` block — `;` terminates whatever statement carries it, and entity forms (`&lt;`, `#35;`) inside sequence text are findings of this class, not exemptions. The bare-`#` class: a `#` in a `flowchart` block's quoted node-label text, or in a `sequenceDiagram` block's message text, that is not already part of an entity form (`#…;`). The `<tag>` class: an angle-bracketed token in `sequenceDiagram` message text other than the intentional `<br/>` and `<br>`. `%%` comment lines SHALL be excluded from all three classes, and the declared v1 residue — flowchart edge labels, subgraph titles, unquoted label text, and every other diagram region or kind — SHALL NOT fire.

#### Scenario: A semicolon in sequence statement text is flagged

```gherkin
Given a sequenceDiagram block whose message text carries a statement-terminating semicolon
When the lint runs
Then it flags the semicolon hazard class
```

#### Scenario: An entity form inside sequence text is flagged, not exempted

```gherkin
Given a sequenceDiagram message containing an entity form whose trailing semicolon trips the statement separator
When the lint runs
Then it flags the semicolon hazard class
```

#### Scenario: A bare hash in a flowchart label and in a sequence message is flagged

```gherkin
Given a flowchart quoted label containing a bare #43 and a sequence message containing a bare (#N)
When the lint runs
Then it flags the bare-hash hazard class for both findings
```

#### Scenario: The verified entity remedy passes in a flowchart label

```gherkin
Given a flowchart quoted label using the #35; entity form
When the lint runs
Then the label passes without a finding
```

#### Scenario: Comment lines never trip a class

```gherkin
Given a %% comment line that mentions a bare hash and an entity form
When the lint runs
Then the comment line passes without a finding
```

#### Scenario: The br exception passes and other angle-bracket tokens fail

```gherkin
Given a sequence message containing <br/> and another sequence message containing <issue>
When the lint runs
Then the <br/> message passes
And the other message is flagged as the tag hazard class
```

### Requirement: Every finding carries a pasteable fix and fails the run
Every finding SHALL carry the file, block index, line number, matched text, hazard class, and a pasteable fix naming the class remedy: the `#35;` entity for a bare `#` in a flowchart label; rewording for a bare `#` in a sequence message, for a semicolon in sequence statement text, and for an angle-bracket token — no entity substitute exists for sequence text that does not itself trip the semicolon class. The lint SHALL report only: it MUST NOT modify the diagrams it checks, and fixes land through the normal change flow. Its outcome semantics SHALL be uniform with no warning tier: any finding fails the run with exit code 1; zero findings passes with exit code 0, the passing verdict naming the scanned and unchecked block counts.

#### Scenario: A finding shows every element of the contract

```gherkin
Given a flowchart quoted label containing a bare #43
When the lint runs
Then the finding names the file, block index, line number, matched text, hazard class, and pasteable fix
And the fix names the #35; entity remedy
```

#### Scenario: Findings fail the run and a clean corpus passes

```gherkin
Given one corpus carrying a flagged hazard and another carrying none
When the lint runs against each
Then the first run exits 1 and the second exits 0
And the passing verdict names the scanned and unchecked block counts
```

#### Scenario: The lint never modifies what it checks

```gherkin
Given a corpus carrying flagged hazards
When the lint runs
Then every diagram it scanned is byte-identical before and after the run
```

### Requirement: The gate runs blocking on every pull request and push to main
The repository's validation boundary SHALL run the **Mermaid lint gate** on every pull request and on every push to `main`, carried by a repo-local workflow that never ships in the **Workflow scaffolding** — a flagged hazard fails the check at review time instead of surfacing as a render error in review. The carrier SHALL follow the agent-pin-gate pattern: minimal permissions (`contents: read`), the unified `actions/checkout` pin, and one step running the stdlib-only lint with the runner's preinstalled `python3`.

#### Scenario: A pull request carrying a hazard shows the failing check

```gherkin
Given an open pull request whose diff adds a flagged hazard to a corpus document
When the repository's checks run on the pull request
Then the mermaid lint gate fails
And the pull request shows the failing status
```

#### Scenario: A push to main carrying a hazard fails the check run

```gherkin
Given a commit on main that lands a flagged hazard in the corpus
When the repository's checks run on the push
Then the mermaid lint gate fails the check run
```

#### Scenario: A clean corpus passes on both events

```gherkin
Given the repository's corpus carrying no flagged hazard
When the mermaid lint gate runs on a pull request or a push to main
Then it passes
```

#### Scenario: The gate never ships to adopters

```gherkin
Given a kit release bundle
When an experiment repository installs or updates the kit
Then no mermaid lint workflow or script is installed
```

### Requirement: The design-stage authoring rule makes the gate the backstop
`openspec/config.yaml`'s `rules: design:` list SHALL carry a rule requiring design artifacts that carry Mermaid diagrams to pass the lint at authoring time, naming the lint tool and the command that runs it — the rule's presence and wording in the config file is the testable surface; the authoring-time effect is prompt-level guidance, not machinery.

#### Scenario: The design rules list carries the authoring rule

```gherkin
Given the rules block of openspec/config.yaml
When a reader looks for the design stage's rules
Then the list carries a rule requiring Mermaid-bearing design artifacts to pass the lint
```

#### Scenario: The rule names the tool and its invocation

```gherkin
Given the design-stage Mermaid rule in openspec/config.yaml
When a reader follows the rule
Then it names the lint tool and the command that runs it
```

### Requirement: Latent corpus findings are normalized, flagged text only
The latent bare-`#` findings present in the corpus at design time — in archived change documents and in `docs/usage.md` — SHALL be normalized in this change to the verified remedy form: flowchart labels to the `#35;` entity, sequence messages to reworded text. Normalization SHALL change only the flagged label or message text — nothing else in the archived artifacts — so the gate is green from its first run on any branch.

#### Scenario: Archived findings are normalized with everything else untouched

```gherkin
Given the archived change documents carrying latent bare-hash findings
When the normalization lands
Then each flagged label or message carries its remedy form
And everything else in each archived artifact is unchanged
```

#### Scenario: The gate is green from day one

```gherkin
Given the normalized corpus
When the mermaid lint gate runs for the first time
Then it passes
```

### Requirement: Gate documentation in the maintainer guide
`docs/maintainer.md` SHALL record the **Mermaid lint gate**: a divergence-manifest row recording the workflow and the tool as repo-local maintainer automation that never ships in the **Workflow scaffolding**, and a Repository Configuration bullet stating what the lint checks, where it runs, and what its failure means.

#### Scenario: The divergence manifest records the gate's artifacts

```gherkin
Given the divergence manifest in docs/maintainer.md
When a reader looks for the mermaid lint gate's workflow and tool
Then the manifest records both as repo-local maintainer automation that never ships
```

#### Scenario: A maintainer finds the gate documented beside the existing gates

```gherkin
Given the maintainer guide's Repository Configuration section
When a maintainer looks for the mermaid lint gate
Then a bullet states what the lint checks, where it runs, and what its failure means
```
