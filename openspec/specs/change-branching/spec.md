# Change Branching Specification

## Purpose

Defines where a change's work lands — an **issue branch** (`<issue-number>-<change-slug>`) cut from `main` before the change's first commit, change work reaching `main` only by pull-request merge (the archive phase's direct metadata commit excepted), the no-auto-git consent rule and phase sequence the `openspec-git-discipline` gates preserve, and the maintainer-docs record that keeps a template sync from silently reverting the forked gates.

## Requirements

### Requirement: Issue branch cut before a change's first commit
Every new change SHALL run on an **issue branch** — `<issue-number>-<change-slug>` cut from `main` before the change's first commit. The branch is created ask-first as part of the requested propose workflow: a decline keeps the standing escape hatch — warn and ask whether to continue intentionally — and no branch or commit is created without the user's consent.

#### Scenario: Propose begins on the issue branch

```gherkin
Given issue #42 tracking a new change add-data-catalog and a clean main
When a contributor or agent starts the propose workflow and accepts the gate's branch step
Then the change's work happens on the branch 42-add-data-catalog cut from main
And no commit for the change has landed on main
```

#### Scenario: Declining the branch keeps the escape hatch

```gherkin
Given the propose workflow offering to cut the issue branch
When the user declines the branch
Then the agent warns and asks whether to continue intentionally
And creates no branch and no commit
```

### Requirement: Change work reaches main only by pull-request merge
A change's planning and implementation commits SHALL reach `main` only by pull-request merge; change work SHALL NOT be committed directly on `main`. The archive phase's direct metadata commit on `main` is lifecycle bookkeeping, not change work, and remains as documented in `docs/usage.md`.

#### Scenario: Planning commits reach main by merge

```gherkin
Given the change's planning artifacts committed on the branch 42-add-data-catalog
When the planning pull request merges into main
Then the change's commits are on main by merge
And apply may start from that main
```

#### Scenario: The archive metadata commit stays direct on main

```gherkin
Given the change's implementation merged back into main
When archive runs from main
Then the sync-and-archive metadata commit lands directly on main carrying Closes #42
And it is the change's only direct commit on main, as lifecycle bookkeeping rather than change work
```

### Requirement: After propose opens the PR from the existing branch
The after-propose gate SHALL offer the planning pull request from the issue branch that already exists, and SHALL NOT offer to create a branch at that point.

#### Scenario: The planning PR is offered from the issue branch

```gherkin
Given the completed planning artifacts on the branch 42-add-data-catalog
When the after-propose checkpoint runs
Then the user is asked to commit any uncommitted artifacts
And offered the planning pull request from 42-add-data-catalog
```

### Requirement: Human review gate
The `openspec-git-discipline` skill SHALL gate every implementation PR merge on explicit, merge-time user approval — a human reviewer is offered the review option first, the PR presented with its link, checks status, and change summary — and the gate SHALL exempt no change type. The planning-PR flow SHALL keep its existing ask-first behavior.

#### Scenario: The gate presents the PR and waits

```gherkin
Given an open implementation PR for a change and its checks green
When the apply workflow reaches the merge step
Then the agent presents the PR's link, checks status, and change summary
And waits for explicit merge-time user approval before merging
```

#### Scenario: A task-list merge step is not approval

```gherkin
Given a change's tasks.md carrying a checked "Merge the implementation PR" step
When the apply workflow reaches that step
Then the agent does not treat the checked step as merge approval
And presents the PR at the gate and waits for the user's explicit approval
```

#### Scenario: The gate covers every change type

```gherkin
Given an implementation PR whose diff touches only documentation or only workflow tooling
When the apply workflow reaches the merge step
Then the PR is presented at the gate exactly like a runtime-code change
And no change type is exempt from the gate
```

#### Scenario: The planning PR keeps its ask-first flow

```gherkin
Given the completed planning artifacts on the issue branch
When the after-propose checkpoint runs
Then the planning pull request is offered ask-first as before
And the human review gate does not apply to the planning pull request
```

### Requirement: Human review gate surfaces
The skill SHALL carry the **Human review gate**'s authoring alignment — future changes' `tasks.md` phrase the implementation-PR step as open-and-gate, with merging as the user-gated step — and `AGENTS.md` SHALL carry a one-line pointer to the gate so agent sessions see it without loading the skill.

#### Scenario: A later change's task list phrases the step open-and-gate

```gherkin
Given the skill's task-list authoring alignment in force
When a later change's tasks.md is authored
Then the implementation-PR step is phrased as open-and-gate with the PR presented at the gate
And merging appears as the user-gated step rather than a pre-authorized item
```

#### Scenario: An agent session sees the gate without the skill

```gherkin
Given an agent session that has read AGENTS.md but not loaded the openspec-git-discipline skill
When the session approaches an implementation PR merge
Then AGENTS.md states the human review gate in its one-line pointer
```

### Requirement: Phase sequence and merge discipline preserved
The **Human review gate** amendment alters the skill's core rule only as the *No-auto-git rule intact* requirement records — the consent sharpening for merges — and SHALL NOT alter the phase sequence, the apply gate, or the archive gate: propose and continue artifacts still merge to `main` before apply starts, apply still begins only from a `main` that contains the proposal, and archive still runs from `main` after the implementation merges back, with the implementation merge itself now presented and user-approved at the gate.

#### Scenario: The apply gate is unchanged

```gherkin
Given a proposal change that exists only on a branch and not on main
When apply is requested
Then the agent refuses to start apply
And asks for the planning merge to main first
```

#### Scenario: The archive gate is unchanged

```gherkin
Given implementation work that has not merged back into main
When archive is requested
Then the agent stops and asks for the implementation merge first
```

### Requirement: No-auto-git rule intact
The skill's consent rule SHALL remain — never create commits, branches, or merges unless the user explicitly asks — sharpened for merges: an approved task-list instruction, including a checked implementation-PR merge step, is explicitly not the user's ask. The gates direct where a change's work lands and when merges happen; they never authorize a git action by themselves, and the implementation merge's authorization lives only in the **Human review gate**'s merge-time approval.

#### Scenario: The gate names the destination without acting

```gherkin
Given an agent session in the propose workflow for a new change
When the user has not asked for any git action
Then no commit, branch, or merge is created
And the gate names the issue branch as where the change's work will land once the user asks
```

#### Scenario: A checked task step is not the user's ask

```gherkin
Given the skill's consent rule and a change's tasks.md step instructing the implementation-PR merge
When the agent works the task list and the step is checked off
Then no merge happens on the step's own authority
And the merge waits for the user's explicit merge-time approval
```

### Requirement: Fork recorded and recoverable in maintainer guidance
`docs/maintainer.md` SHALL record the `openspec-git-discipline` amendment's full surface in its divergence manifest as a fork of a vendored skill — the three amended gates (the two issue-branch gates and the **Human review gate**), the consent-rule and Red-Flag sharpening, and the task-list authoring alignment — and its drift-impact guidance SHALL state the recovery procedure: hand-merge upstream changes into `.agents/skills/openspec-git-discipline/` and re-apply the entire amendment surface after any sync, because a naive sync silently reverts it. The manifest's `AGENTS.md` row SHALL record every pointer line `AGENTS.md` carries — the intent-prompt pointer, the **issue branch** convention, and the **Human review gate** — so each divergence is re-applied rather than silently dropped.

#### Scenario: A maintainer finds the fork in the divergence manifest

```gherkin
Given the divergence manifest in docs/maintainer.md
When a maintainer looks for the openspec-git-discipline skill
Then a row records the full amendment surface as a deliberate fork of a vendored skill with its reason
And the surface names the three gates, the consent-rule sharpening, and the task-list authoring alignment
```

#### Scenario: A template sync survives the drift-impact guidance

```gherkin
Given a template sync that overwrote .agents/skills/openspec-git-discipline/
When the maintainer follows the drift-impact entry
Then upstream changes are hand-merged into the skill
And the entire amendment surface is re-applied so the issue-branch policy and the human review gate survive the sync
```

#### Scenario: The AGENTS.md manifest row records its pointer lines

```gherkin
Given the AGENTS.md row of the divergence manifest in docs/maintainer.md
When a maintainer reconciles AGENTS.md after a template sync
Then the row names the intent-prompt pointer, the issue-branch convention line, and the human review gate line
And each recorded divergence is re-applied rather than silently dropped
```

### Requirement: Contributor and agent surfaces carry the naming rule
`CONTRIBUTING.md`'s pull-request section SHALL carry the `<issue-number>-<change-slug>` naming rule for a change's planning branch — the documented `<issue>-apply-<change>` implementation pattern is unchanged — and `AGENTS.md` SHALL carry a one-line pointer to the issue-branch convention so agent sessions see it without loading the skill.

#### Scenario: A contributor finds the naming rule

```gherkin
Given the pull-request section of CONTRIBUTING.md
When a contributor prepares the planning pull request for issue #42's change add-data-catalog
Then the section tells them to branch from main as 42-add-data-catalog before the change's first commit
```

#### Scenario: An agent session sees the convention without the skill

```gherkin
Given an agent session that has read AGENTS.md but not loaded the openspec-git-discipline skill
When the session starts work on a new change
Then AGENTS.md states the issue-branch convention naming the branch pattern
```
