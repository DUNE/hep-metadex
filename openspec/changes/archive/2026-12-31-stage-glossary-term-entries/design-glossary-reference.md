# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The published site whose staged glossary pages the transform restructures into per-term heading blocks. |
| Two-tier link rewrite | `glossary/technical.md` | Runs after the transform, so its two-tier guarantees hold over exactly the staged text written to the tree. |
| In-site root | `glossary/technical.md` | The `glossary/` root keys the transform's input-identification rule — path-based, not content-based. |
| Maintainer toolchain | `glossary/technical.md` | The Python + uv toolchain the transform lands in; stays stdlib-only with no collation dependency. |
| Workflow scaffolding | `glossary/technical.md` | Untouched by the change; the kit-owned glossary skill's mandated table format stands. |
| Kit release | `glossary/technical.md` | No release follows from this change; no kit channel is touched. |
| Kit reminder | `glossary/technical.md` | Stays green — no kit path moves, so the advisory review-time check never flags. |
| Org-neutral | `glossary/domain.md` | The property the transform's emitted text keeps: relative links resolved by the rewrite, never rewritten in sources. |
| Issue branch | `glossary/technical.md` | `117-stage-glossary-term-entries`, cut from main before the change's first commit; carries the planning PR. |
