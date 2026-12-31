# Experiment References Specification

## MODIFIED Requirements

### Requirement: Spec index injection
When an artifact workflow runs in a connected **experiment repository**, its instructions SHALL include the **OpenSpec Store**'s **spec index** — every spec the store publishes, **self-specs** and **common capability** specs alike, each with a one-line summary and the exact command to fetch it.

#### Scenario: A change workflow sees the OpenSpec Store's specs

```gherkin
Given dune-metadex connected to a hep-metadex OpenSpec store that publishes a provenance spec
When an artifact workflow creates a change artifact in dune-metadex
Then the workflow instructions list provenance with a one-line summary
And include the fetch command that names the hep-metadex OpenSpec store
```

#### Scenario: A change workflow sees the store's self-specs

```gherkin
Given dune-metadex connected to a hep-metadex OpenSpec store that publishes its self-specs
When an artifact workflow creates a change artifact in dune-metadex
Then the workflow instructions list the self-specs with one-line summaries
And include the fetch command that names the hep-metadex OpenSpec store
```
