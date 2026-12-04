# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The system whose publishing boundary this ADR widens from docs pages to staged reference content. |
| Reference content | `glossary/technical.md` | Defined by change `publish-reference-content-in-site` (issue #48); the row lands in `glossary/technical.md` during its implementation. The glossary/ADR/spec/change-archive set this ADR stages in-site. |
| Two-tier link rewrite | `glossary/technical.md` | Defined by change `publish-reference-content-in-site` (issue #48); the row lands in `glossary/technical.md` during its implementation. The link policy this ADR records, replacing ADR-0007's single-tier rule. |
| Org-neutral | `glossary/domain.md` | Property the docs sources keep — relative `../` links, no org names — because the staging pass owns the target mapping. |
| Workflow scaffolding | `glossary/technical.md` | The kit this ADR protects: kit-owned paths are read by staging but never rewritten or newly staged. |
| Maintainer toolchain | `glossary/technical.md` | Home of the staging pass that absorbs the new staging, rewrite, and nav-derivation work. |
