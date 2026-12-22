# PR Project Inheritance Specification

## Purpose

Defines the repo-local advisory automation that adds a pull request to the GitHub Projects its title-referenced issue belongs to — the terminal `(#N)` title parse with untrusted-input hygiene, the event-time additive-only propagation across every project of the referenced issue, the advisory-only skip and failure posture that can never block a pull request or fail its checks, and the repository-secret credential constraint under which project writes run — a personal access token or GitHub App secret, never `GITHUB_TOKEN`.

## Requirements

### Requirement: A pull request inherits its issue's projects at event time
The repository SHALL carry a repo-local advisory workflow, `.github/workflows/pr-project-inheritance.yml` — never part of the **workflow scaffolding** — that runs on pull request `opened` and `edited` events, parses the issue reference from the title's terminal `(#N)` suffix, resolves the GitHub Projects the referenced issue belongs to at that moment — no project is named in the workflow — and adds the pull request to each.

#### Scenario: A referenced issue's project is inherited on open

```gherkin
Given an issue that belongs to a GitHub Project
And a maintainer opens a pull request whose title ends in the issue's (#N) suffix
When the workflow runs on the opened event
Then the pull request is a member of that project
```

#### Scenario: Every project of a multi-project issue is inherited

```gherkin
Given an issue that belongs to two GitHub Projects
And a pull request whose title ends in the issue's (#N) suffix
When the workflow runs
Then the pull request is a member of both projects
```

### Requirement: Propagation is additive-only
The workflow's propagation SHALL be additive-only: it SHALL NOT remove a pull request from any project, and it SHALL NOT track projects the issue joins after the pull request's last evaluated event.

#### Scenario: A project joined later is not retroactively inherited

```gherkin
Given an open pull request whose title ends in an issue's (#N) suffix
And the issue joins a second GitHub Project after the pull request opened
When no further opened or edited event fires for the pull request
Then the pull request is not a member of the second project
```

#### Scenario: An edited reference adds without removing

```gherkin
Given an open pull request whose title ends in issue #12's (#N) suffix
And the pull request is a member of issue #12's projects
When the title is edited to end in issue #34's (#N) suffix
And the workflow runs on the edited event
Then the pull request is a member of issue #34's projects
And the pull request remains a member of issue #12's projects
```

### Requirement: Skips and failures are advisory and isolated
A pull request whose title carries no terminal `(#N)` suffix MUST be skipped gracefully. A reference that does not resolve — a nonexistent issue number, or a number that resolves outside the repository — MUST draw at most an advisory annotation. A project the credential cannot access MUST be skipped per project without aborting the remaining projects. No skip, failure, or missing outcome MUST fail the workflow's check status, and the check MUST NOT be made a required status in branch protection.

#### Scenario: No reference is skipped without failure

```gherkin
Given an open pull request whose title carries no issue reference
When the workflow runs
Then it performs no project additions
And the pull request's checks show no failing status from the workflow
```

#### Scenario: An unresolvable reference draws at most an advisory

```gherkin
Given an open pull request whose title ends in the suffix of a nonexistent issue number
When the workflow runs
Then the pull request is added to no project
And at most an advisory annotation notes the unresolvable reference
And the pull request's checks show no failing status from the workflow
```

#### Scenario: One inaccessible project does not stop the others

```gherkin
Given an issue that belongs to two GitHub Projects
And the workflow's credential can access only one of them
When the workflow runs
Then the pull request is added to the accessible project
And the inaccessible project is skipped with an advisory annotation at most
```

### Requirement: The pull request title is untrusted input
The pull request title MUST be treated as untrusted input: values derived from it MUST reach processing through environment variables, never through inline template interpolation into a shell command or query string. Title content MUST NOT alter which commands run — it can only supply the parsed reference or cause a skip.

#### Scenario: Hostile title content is inert data

```gherkin
Given an open pull request whose title embeds shell metacharacters around a valid issue suffix
When the workflow runs
Then the metacharacters have no effect on the run
And the suffix is parsed and evaluated as data
```

### Requirement: Sequential re-runs never duplicate
Re-running the workflow on a pull request that already belongs to the resolved projects MUST NOT create duplicate project items. Concurrent runs carry a known race with no API-level dedupe; the design carries the mitigation.

#### Scenario: A re-run on an already-added pull request changes nothing

```gherkin
Given an open pull request that is already a member of its issue's projects
When the workflow runs again on an edited event
Then the pull request's project membership is unchanged
And no duplicate project item exists on any of those projects
```

### Requirement: Project writes use a repository-secret credential
Project-writing calls MUST NOT use `GITHUB_TOKEN`, which is repository-scoped and cannot access Projects; they MUST run as a personal access token or GitHub App secret stored as a repository secret. Every action the workflow uses MUST satisfy the DUNE organization's Actions policy — DUNE-owned, GitHub-created, or allowlisted. A missing or invalid credential MUST be a graceful-skip condition with an advisory annotation, never a failed check.

#### Scenario: A missing credential skips gracefully

```gherkin
Given a repository where the project-writing secret is not configured
And a pull request is opened
When the workflow runs
Then the run completes with an advisory annotation about the missing credential
And the pull request's checks show no failing status from the workflow
```

#### Scenario: The workflow uses no action outside the policy

```gherkin
Given the repository's Actions policy permits only DUNE-owned, GitHub-created, or allowlisted actions
When the workflow file is inspected
Then every action it names satisfies the policy
```
