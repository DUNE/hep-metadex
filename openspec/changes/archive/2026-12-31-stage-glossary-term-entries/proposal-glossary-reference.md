# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The published site whose staged glossary pages gain alphabetized per-term heading entries and a populated on-page navigation. |
| Two-tier link rewrite | `glossary/technical.md` | The build-time link policy the glossary presentation transform composes before; links inside term content keep resolving by its tiers. |
| In-site root | `glossary/technical.md` | `glossary/` is already one; the transform's input-identification rule points to the page's repository path under it. |
| Maintainer toolchain | `glossary/technical.md` | The Python + uv toolchain the staging pass lives in; unchanged in shape, one more step inside it. |
| Workflow scaffolding | `glossary/technical.md` | Untouched; every touched path is repo-local and off the copy-list, and the kit-owned glossary skill's format stands. |
| Kit release | `glossary/technical.md` | No release follows from this change; the kit-owned glossary skill it ships is untouched. |
| Kit version file | `glossary/technical.md` | No bump occurs, so the Kit reminder stays green. |
| Kit reminder | `glossary/technical.md` | The advisory review-time check that stays green because no copy-list path is touched. |
| Org-neutral | `glossary/domain.md` | The property term-content links keep in the sources; the two-tier rewrite resolves them in the staged copy. |
