# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Model pin | `glossary/technical.md` | The adopter-owned project-local `agents.<id>.model` reference that a kit-shipped frontmatter pin would override; deliberately not used for the gated frontmatter pin itself. |
| Agent pin gate | `glossary/technical.md` (new entry, added during implementation) | The repo-local validation check this change adds; names the new capability `agent-pin-gate`. |
| Kit release | `glossary/technical.md` | The harm scenario (an active pin shipping silently in a kit release) and the conditional kit-release implication of the carrier decision. |
| Kit release gate | `glossary/technical.md` | The archive-time containment gate named in two of the three open decisions (extension target; release-side refusal anchor). |
| Workflow scaffolding | `glossary/technical.md` | The kit whose unpinned-agents invariant the gate enforces; adopters are the downstream beneficiaries. |
| Maintainer toolchain | `glossary/technical.md` | The ADR-0006 Python/uv discipline the check script and its unit-test suite live within, stdlib-only. |
