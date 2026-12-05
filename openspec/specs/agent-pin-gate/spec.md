# Agent Pin Gate Specification

## Purpose
Defines the enforcement layer over the kit's unpinned-agents invariant (`harness-model-config`'s "Kit ships unpinned agent roles") — the repo-local **Agent pin gate** check that fails when any kit-owned agent file carries an active `model:` frontmatter pin, the validation-boundary wiring that runs the gate on every pull request and push to `main`, the release-side refusal that keeps a pinned bundle from publishing, and the maintainer-guide documentation that records the gate.

## Requirements

### Requirement: Validation-time active-pin gate
The repository SHALL carry a repo-local **Agent pin gate** — a stdlib-only check in the **Maintainer toolchain**, never part of the **Workflow scaffolding** — that fails when any kit-owned agent file carries an active `model:` frontmatter pin: an uncommented, unindented `model:` key with a non-empty value inside the file's leading YAML frontmatter block. The gate SHALL derive the kit-owned agent directory from the `KIT-MANIFEST.yaml` `paths:` block (the single copy-list source) and SHALL fail loudly when the manifest is unreadable or the agent directory is not kit-owned per the manifest, never silently treating the agent files as unmanaged. The gate MUST NOT trip on commented placeholder `# model:` lines, on comment-only mentions such as the warning lines, or on `model:` mentions outside the frontmatter block. On failure the gate SHALL name each offending file and point at the documented invariant (`docs/harnesses/opencode.md` § "What the Kit Guarantees").

#### Scenario: An active frontmatter pin fails the check

```gherkin
Given a kit-owned agent file whose frontmatter carries an uncommented model: key with a value
When the agent pin gate runs
Then it fails
And the failure message names the offending file
And the failure message points at docs/harnesses/opencode.md § "What the Kit Guarantees"
```

#### Scenario: Commented placeholders and warning comments pass

```gherkin
Given the kit-owned agent files carrying placeholder # model: lines and their warning comments
When the agent pin gate runs
Then it passes
And no placeholder line or warning comment trips it
```

#### Scenario: A model mention outside the frontmatter block passes

```gherkin
Given a kit-owned agent file whose body mentions model: outside its frontmatter block
When the agent pin gate runs
Then it passes
```

#### Scenario: The gate reads kit ownership from the manifest

```gherkin
Given the KIT-MANIFEST.yaml paths: block as the single copy-list source
When the agent pin gate decides which files to scan
Then it derives the kit-owned agent directory from the paths: block
```

#### Scenario: An unclassified agent directory fails loudly

```gherkin
Given a manifest whose paths: block does not classify the agent directory as kit-owned
When the agent pin gate runs
Then it fails loudly rather than silently treating the agent files as unmanaged
```

### Requirement: The gate runs on every pull request and push to main
The repository's validation boundary SHALL run the **Agent pin gate** on every pull request and on every push to `main`, carried by a repo-local workflow that never ships in the **Workflow scaffolding** — an active pin fails loudly at review time instead of shipping silently.

#### Scenario: A pull request carrying an active pin shows the failing check

```gherkin
Given an open pull request whose diff adds an active model: pin to a kit-owned agent file
When the repository's checks run on the pull request
Then the agent pin gate fails
And the pull request shows the failing status
```

#### Scenario: A push to main carrying an active pin fails the check run

```gherkin
Given a commit on main that lands an active model: pin in a kit-owned agent file
When the repository's checks run on the push
Then the agent pin gate fails the check run
```

#### Scenario: A clean tree passes on both events

```gherkin
Given the repository's kit-owned agent files carrying only commented placeholders
When the agent pin gate runs on a pull request or a push to main
Then it passes
```

#### Scenario: The gate never ships to adopters

```gherkin
Given a kit release bundle
When an experiment repository installs or updates the kit
Then no agent pin gate workflow or script is installed
```

### Requirement: The release workflow refuses a bundle carrying an active pin
The kit release workflow SHALL run the **Agent pin gate** on the version-bump path before publishing and SHALL refuse to publish a **Kit release** whose bundle carries an active `model:` pin in a kit-owned agent file — defense-in-depth behind the validation boundary, not a replacement for it.

#### Scenario: A bundle carrying an active pin is not published

```gherkin
Given a kit version bump whose checkout carries an active model: pin in a kit-owned agent file
When the release workflow reaches its pre-publish gates
Then the agent pin gate fails
And no kit release is published
```

#### Scenario: A clean bump passes the release-side gate

```gherkin
Given a kit version bump whose agent files carry no active pins
When the release workflow reaches its pre-publish gates
Then the agent pin gate passes
```

### Requirement: Gate documentation in the maintainer guide
`docs/maintainer.md` SHALL record the **Agent pin gate** alongside the existing invariant documentation — what the gate checks, where it runs, and what its failure means — and the divergence manifest SHALL record the gate's workflow and script as repo-local maintainer automation that never ships in the **Workflow scaffolding**.

#### Scenario: A maintainer finds the gate documented beside the invariant

```gherkin
Given the maintainer guide's Repository Configuration section
When a maintainer looks for the agent pin gate
Then it is recorded beside the existing ADR-0015 invariant documentation
And it states what the gate checks, where it runs, and what its failure means
```

#### Scenario: The divergence manifest records the gate's artifacts

```gherkin
Given the divergence manifest in docs/maintainer.md
When a reader looks for the agent pin gate's workflow and script
Then the manifest records both as repo-local maintainer automation that never ships in the workflow scaffolding
```
