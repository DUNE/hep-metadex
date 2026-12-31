# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Docs style guide | `glossary/technical.md` | The governed document this change lands at `docs/style-guide.md`; the design's D1 settles its form (prose rule set, never spec-as-source) and D6 its glossary entry. |
| Self-spec | `glossary/technical.md` | The spec category the new `docs-style-guide` capability joins — D1 assigns the wiring to it and keeps the rule text out. |
| Agent harness | `glossary/technical.md` | The docs-writing tool layer the explicit AGENTS.md pointer addresses; a stakeholder and a scenario actor. |
| Documentation site | `glossary/technical.md` | The publication surface D4 wires the guide into through the committed nav's Maintainers section. |
| Mermaid lint gate | `glossary/technical.md` | The check this design's own diagram must satisfy and the guide's hazard-shaped examples must stay inert against (D2). |
| Kit release | `glossary/technical.md` | The discipline D5 rides end to end: PATCH 1.2.4, changelog entry, release on merge, archive-gate containment. |
| Kit version file | `glossary/technical.md` | `.metadex-kit`, bumped 1.2.3 → 1.2.4 by this change. |
| Kit release gate | `glossary/technical.md` | The archive-phase hold that clears once the 1.2.4 release publishes. |
| Kit reminder | `glossary/technical.md` | The advisory review-time check satisfied by the riding bump. |
| Workflow scaffolding | `glossary/technical.md` | The kit whose copy-list carries `AGENTS.md` — the surface whose edit triggers the kit discipline, and the layering context ADR-0008 pins. |
| Maintainer toolchain | `glossary/technical.md` | The uv-managed toolchain through which the strict build and the Mermaid lint run in the migration plan. |
| Two-tier link rewrite | `glossary/technical.md` | The build-time policy that resolves the guide's relative links into `glossary/` and `adr/` as staged in-site pages (ADR-0014, ADR-0018). |
| Spec index | `glossary/technical.md` | The unfiltered injection the new self-spec joins at archive, per ADR-0021. |
