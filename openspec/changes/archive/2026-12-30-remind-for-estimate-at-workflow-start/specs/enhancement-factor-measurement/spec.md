# Enhancement Factor Measurement Specification

## ADDED Requirements

### Requirement: The new and propose workflows remind for the unassisted baseline estimate at workflow start
The start of a new or propose workflow on an identifiable issue — one named by number or linked in the **intent material** — SHALL check the issue body for the pinned estimate label and, when the body lacks it, prompt the maintainer once for their **unassisted baseline estimate** before the change's **issue branch** is cut. A body whose estimate text does not parse as the pinned format — absent or malformed — SHALL be treated as lacking the label, the same notion the measurement automation applies. The prompt SHALL link the rubric section of `docs/measurement.md`, SHALL ask for the maintainer's number, and SHALL NOT suggest or influence one. On the maintainer's answer, the workflow SHALL record the number in the pinned label in the issue body; when the body cannot be edited, the workflow SHALL say so and proceed. A decline SHALL proceed without blocking — an unestimated change is simply unmeasured. When the body carries a parseable pinned label, the workflow SHALL proceed silently and SHALL NOT surface the estimate. When no issue is identifiable from the intent, no reminder SHALL fire. The reminder instruction SHALL live in the `openspec/config.yaml` context block — the repo-local injection point, never part of the **Workflow scaffolding** — and no kit-owned path SHALL change: the issue form, the intent-prompt guidelines, and the vendored skills stay untouched. The measurement document's filer checklist SHALL record the reminder as the last clean moment to add the label.

#### Scenario: A missing estimate label prompts once before the branch cut

```gherkin
Given a propose workflow starting on an issue whose body lacks the pinned estimate label
When the workflow reaches its estimate check
Then the maintainer is prompted once for their unassisted baseline estimate
And the prompt precedes the cutting of the issue branch
```

#### Scenario: An existing estimate is never surfaced

```gherkin
Given a new or propose workflow starting on an issue whose body carries the pinned estimate label
When the workflow reaches its estimate check
Then the workflow proceeds silently
And the estimate is never surfaced to the maintainer
```

#### Scenario: A malformed label counts as missing

```gherkin
Given a propose workflow starting on an issue whose estimate text does not parse as the pinned label
When the workflow reaches its estimate check
Then the maintainer is prompted for their unassisted baseline estimate
```

#### Scenario: The prompt links the rubric and suggests no number

```gherkin
Given the estimate reminder prompting the maintainer
When the maintainer reads the prompt
Then it links the rubric section of the measurement document
And it asks for the maintainer's number
But it suggests no number
```

#### Scenario: The maintainer's answer is recorded in the pinned label

```gherkin
Given the estimate reminder prompting the maintainer
When the maintainer answers with their number
Then the issue body carries the pinned estimate label with the maintainer's number
```

#### Scenario: A decline proceeds without blocking

```gherkin
Given the estimate reminder prompting the maintainer
When the maintainer declines to estimate
Then the workflow proceeds without blocking
And the change is simply unmeasured
```

#### Scenario: An uneditable issue body never blocks

```gherkin
Given the estimate reminder and the maintainer's answer
When the issue body cannot be edited
Then the workflow says so and proceeds
And nothing blocks the change
```

#### Scenario: No identifiable issue, no reminder

```gherkin
Given a new workflow starting from an intent that names no issue and links none
When the workflow reaches its estimate check
Then no reminder fires
```

#### Scenario: The reminder rides the repo-local context block

```gherkin
Given the reminder instruction as delivered
When its carrier paths are inspected
Then it lives in the openspec config context block
And the issue form, the intent-prompt guidelines, and the skills are unchanged
```

#### Scenario: The filer checklist records the last clean moment

```gherkin
Given the measurement document's filer checklist
When a filer reads it before filing a change issue
Then it records that the propose workflow reminds for the estimate when the label is missing
And it names that moment the last clean one to add the label
```
