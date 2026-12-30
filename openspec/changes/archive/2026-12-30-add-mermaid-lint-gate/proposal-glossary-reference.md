# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Mermaid lint gate | `glossary/technical.md` (new entry, added during implementation) | The repo-local validation check this change adds; names the new capability `mermaid-lint-gate`. |
| Maintainer toolchain | `glossary/technical.md` | The ADR-0006 Python/uv discipline the lint tool and its unit-test suite live within — stdlib-only, zero new dependencies. |
| Workflow scaffolding | `glossary/technical.md` | What the gate never ships in; the divergence-manifest row records the workflow and tool as repo-local maintainer automation. |
| Kit release | `glossary/technical.md` | The conditional implication named in the out-of-scope note (a `c4-diagrams` fork would need its own change and a kit release) and the no-kit-release expectation in Impact. |
| Agent pin gate | `glossary/technical.md` | The blocking-pattern precedent for the posture decision and the carrier-workflow pattern (`agent-pin-gate.yml`). |
| Kit reminder | `glossary/technical.md` | The advisory precedent for the posture decision and the diff-scoped precedent for the changed-files scope branch. |
