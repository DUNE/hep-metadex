# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The system being extended — its staging wrapper gains reference staging, the two-tier rewrite, and derived Reference navigation. |
| Reference content | `glossary/technical.md` | Defined by this change; the row lands in `glossary/technical.md` during implementation. The four roots the design stages under `reference/`. |
| Two-tier link rewrite | `glossary/technical.md` | Defined by this change; the row lands in `glossary/technical.md` during implementation. D3's single rule: in-site iff the target is a published site page; ADR-0014 records it. |
| Maintainer toolchain | `glossary/technical.md` | Where the staging pass and its tests live; unchanged in shape — same Python/uv toolchain, same Zensical pin. |
| Workflow scaffolding | `glossary/technical.md` | Untouched: no kit path is edited or newly staged; `docs/intent-prompt-guidelines.md` keeps its existing staged treatment. |
| Org-neutral | `glossary/domain.md` | Property preserved: docs sources keep relative `../` links; the staging pass owns the target mapping. |
| Kit release | `glossary/technical.md` | Not triggered: no kit paths change, so no release follows. |
| Issue branch | `glossary/domain.md` | The migration plan's single-PR vehicle: `48-publish-reference-content-in-site`. |
