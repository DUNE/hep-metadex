# Adopter Onboarding Specification

## MODIFIED Requirements

### Requirement: Quick start from a fresh repository
The README SHALL provide an adopter-facing quick start that takes a newcomer from a fresh **experiment repository** to a connected one — **workflow scaffolding** installed from a versioned kit release (checksum-verified and provenance-stamped), **Store reference** declared, doctor green, spec-validation CI and the issue form in place per the adopter's host — without requiring any other document. The quick start MUST claim a bootstrap step only once the worked example, DUNE Metadex, has verified it: the **experiment repository** gains the spec-validation workflow and the issue form before the documentation claims them as steps.

#### Scenario: A stranger bootstraps an experiment repository

```gherkin
Given a newcomer with a fresh experiment repository and a machine with git and the OpenSpec CLI
When the newcomer follows the README quick start
Then the repository contains the installed workflow scaffolding and an openspec config declaring the hep-metadex store reference
And the installed kit carries the version file of the release it came from
And openspec doctor verifies the store reference
```

#### Scenario: The quick start installs a verified kit from a release

```gherkin
Given the README quick start naming a kit release
When the newcomer follows its kit-install steps
Then the kit arrives from that release's bundle
And its checksums verify against the release's SHA256SUMS
```

#### Scenario: A GitHub-hosted newcomer ends the quick start with a validation gate

```gherkin
Given a newcomer with a fresh GitHub-hosted experiment repository
When the newcomer follows the README quick start through its CI step
Then the repository contains the spec-validation workflow alongside the installed workflow scaffolding
And the workflow runs openspec validate --all over all specs and changes, gating on valid: true
```

#### Scenario: The claimed CI step is verified on the worked example

```gherkin
Given the README quick start claiming the spec-validation CI step
When a visitor checks dune-metadex, the worked example the quick start cites
Then the spec-validation workflow is present in that repository
And its CI gates openspec validate --all on valid: true
```

#### Scenario: The claimed issue-form step is verified on the worked example

```gherkin
Given the README quick start claiming the issue-form step
When a visitor checks dune-metadex, the worked example the quick start cites
Then the issue form and its config are present in that repository
And its new issues open through the intent-material form
```
