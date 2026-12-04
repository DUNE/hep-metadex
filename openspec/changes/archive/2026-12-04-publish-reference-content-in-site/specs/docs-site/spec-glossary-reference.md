# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The capability whose delta this is — the Zensical-built published site whose build now stages reference content. |
| Reference content | `glossary/technical.md` | Defined by this change; the row lands in `glossary/technical.md` during implementation. The glossary/ADR/spec/change-archive set the staging requirement names. |
| Two-tier link rewrite | `glossary/technical.md` | Defined by this change; the row lands in `glossary/technical.md` during implementation. The modified Out-of-tree link resolution requirement's policy: in-site-root targets resolve as staged pages, remaining root targets as absolute GitHub URLs. |
| Org-neutral | `glossary/domain.md` | Property the docs sources keep (relative `../` links); the rewrite happens at build time, never in the sources. |
| Workflow scaffolding | `glossary/technical.md` | The kit the staging requirement protects: no kit source is modified and no kit path is newly staged. |
