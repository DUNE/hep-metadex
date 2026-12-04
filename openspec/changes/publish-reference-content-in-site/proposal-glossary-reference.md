# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The artifact's subject throughout — the Zensical-built published site whose reference content this change stages in-site. |
| Reference content | `glossary/technical.md` | Defined by this change; the row lands in `glossary/technical.md` during implementation. Names the glossary/ADR/spec/change-archive set staged into the site as pages. |
| Two-tier link rewrite | `glossary/technical.md` | Defined by this change; the row lands in `glossary/technical.md` during implementation. The link policy: in-site-root targets resolve as site pages, remaining root targets as absolute GitHub URLs. |
| HSF affiliation | `glossary/domain.md` | The evaluation case whose governance-depth reading (decisions, specs, change history) this change serves without leaving the site. |
| Intent material | `glossary/domain.md` | Issue #48's structured body, which collects the ADR-0007 and #22 provenance notes and extends the scope to specs and archives. |
| Org-neutral | `glossary/domain.md` | Property the docs sources keep (relative `../` links, no org names); the staging pass owns the target mapping so a hosting move edits only `zensical.toml` facts. |
| Workflow scaffolding | `glossary/technical.md` | The untouched adopter-facing kit; staging reads kit-owned paths such as `openspec/schemas/` but never rewrites them, and no kit path is newly staged. |
| Maintainer toolchain | `glossary/technical.md` | Where the staging pass lives (`tools/docs_site.py`); unchanged in shape — no new dependency, no runtime. |
| Kit release | `glossary/technical.md` | Not triggered: none of the changed paths is a kit path in KIT-MANIFEST.yaml. |
