# Harness Model Config Specification

## Purpose

Defines per-task model routing for **workflow scaffolding** adopters, owned by the adopter: kit-owned agent files ship without model pins, personal harness configuration is adopter-owned and never bundled, installed, or fast-forwarded by the kit, and the supported method ships as kit-owned documentation — with OpenCode as the first documented instance and future agent-harness pages extending the same capability.

## Requirements

### Requirement: Kit ships unpinned agent roles
Kit-owned agent files SHALL ship without an active `model` pin, so per-deployment model pins in project-local configuration apply to every actor. Agent files that carry placeholder model lines SHALL keep them commented, accompanied by a warning that uncommenting one overrides every adopter's project-local configuration.

#### Scenario: The shipped agents carry no active pin

```gherkin
Given the kit bundle's agent files under .opencode/agent/
When a reader or tool inspects their frontmatter
Then no agent file carries an active model pin
```

#### Scenario: Placeholder model lines stay commented with their warning

```gherkin
Given the kit-owned agent files that carry placeholder model lines
When a reader inspects a placeholder
Then the model line remains commented
And an adjacent warning states that uncommenting it overrides adopter project-local configuration
```

#### Scenario: An adopter's pin reaches a model-free kit agent

```gherkin
Given a kit-owned agent file with no active model pin
And an adopter's project-local OpenCode configuration pinning that agent's model
When a session in that repository spawns the agent
Then the spawned actor runs on the adopter's pinned model
```

### Requirement: Adopter-owned personal configuration
The personal OpenCode configuration files — `opencode.json` and `opencode.jsonc`, at the repository root or directly under `.opencode/` — SHALL be adopter-owned: the repository's `.gitignore` SHALL exclude them so they cannot be swept into an accidental commit, and kit installs and updates SHALL leave them untouched (the KIT-MANIFEST classification that enforces this lives in the `kit-releases` capability).

#### Scenario: Gitignore covers the personal configuration paths

```gherkin
Given the repository's .gitignore
When git check-ignore runs for opencode.json and opencode.jsonc at the repository root and directly under .opencode/
Then each path is ignored
```

#### Scenario: A kit update leaves personal configuration alone

```gherkin
Given an experiment repository holding an adopter's opencode.json or opencode.jsonc
When a kit install or update reconciles the repository
Then the personal configuration file is unchanged
```

### Requirement: Inert shipped template
`opencode.json.example` SHALL be inert when copied: apart from the `$schema` reference, every configuration example — agent model pins and provider definitions alike — SHALL be commented out, credential examples SHALL use `{env:VAR}` substitution, and provider and model identifiers SHALL be placeholders, never real identifiers or addresses.

#### Scenario: Copying the template configures nothing

```gherkin
Given opencode.json.example copied verbatim to opencode.json
When OpenCode loads the repository's configuration
Then no agent gains a model pin
And no provider is configured
```

#### Scenario: No real credentials or identifiers ship

```gherkin
Given the shipped opencode.json.example
When a reader scans its credential and identifier positions
Then every credential example uses {env:VAR} substitution
And every provider and model identifier is a placeholder
```

### Requirement: Documented method ships with the kit
The supported model-pinning method SHALL ship as kit-owned documentation under `docs/harnesses/` and publish on the **Documentation site**: the configuration split — providers, keys, and the default model in the user's global OpenCode configuration; per-actor **model pins** in project-local `opencode.json(c)` — the personal-config workflow, and the variant levers. The page SHALL be reachable from the site's where-to-start list and the setup guide's Agent-Assisted Bootstrap section.

#### Scenario: An adopter follows the method without editing kit files

```gherkin
Given the kit-shipped harness documentation and a repository running the kit
When the adopter follows the documented method
Then they pin per-actor models in their own project-local OpenCode configuration
And no kit-owned file is edited
```

#### Scenario: The method is reachable from the onboarding path

```gherkin
Given the published documentation site
When a reader opens the where-to-start list or the setup guide's Agent-Assisted Bootstrap section
Then the OpenCode harness page is reachable from both
```

### Requirement: Documentation records the override invariant and a linked worked example
The harness documentation SHALL record that an agent-file frontmatter pin overrides project-local configuration and cannot be overridden without editing the kit-owned file, stating the OpenCode version the behavior was verified against. Its worked example SHALL link the provider's published client-configuration documentation with attribution rather than embed provider configuration, so no credential, endpoint, or model catalog is forked into kit-owned documentation.

#### Scenario: The override invariant is recorded with its verified version

```gherkin
Given the harness documentation
When a reader looks for the frontmatter override behavior
Then it records that an agent-file model pin overrides project-local configuration
And it names the OpenCode version the behavior was verified against
```

#### Scenario: The worked example links published provider documentation

```gherkin
Given the worked example inside the harness documentation
When a reader follows it
Then it links the provider's published client-configuration page with attribution
And no provider configuration is embedded in the kit-owned documentation
```
