# Bootstrap Command Specification

## MODIFIED Requirements

### Requirement: Config authoring
The command SHALL write `openspec/config.yaml` with the intent-driven schema, a `references:` block naming the HEP Metadex store id and remote, a `context:` block describing the repository's real domain and tech stack, and stage rules mirroring HEP Metadex. The command MUST NOT add a `store:` line, and in a brownfield repository it MUST NOT overwrite an existing config beyond the references block.

#### Scenario: A greenfield config is authored without a store line

```gherkin
Given a repository with no existing openspec config
When the command authors the configuration
Then openspec/config.yaml declares the intent-driven schema
And a references block naming the HEP Metadex store id and remote
And a context block describing the repository's real domain and tech stack
And no store: line anywhere in the file
```

#### Scenario: A brownfield config is preserved beyond the references block

```gherkin
Given a brownfield repository whose openspec config already declares its schema, context, and stage rules
When the command authors the configuration
Then only the references block is added
And the existing schema, context, and stage rules are preserved
```
