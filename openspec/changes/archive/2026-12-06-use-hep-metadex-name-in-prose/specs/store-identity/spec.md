# OpenSpec Store Identity Specification

## MODIFIED Requirements

### Requirement: OpenSpec Store identity metadata
The HEP Metadex repository SHALL include **OpenSpec Store** identity metadata at `.openspec-store/store.yaml` declaring the id `hep-metadex`.

#### Scenario: Doctor confirms OpenSpec Store metadata

```gherkin
Given the hep-metadex repository on a machine where it is registered as an OpenSpec store
When a maintainer runs openspec doctor from the repository root
Then the doctor output reports the OpenSpec store hep-metadex with valid metadata
```
