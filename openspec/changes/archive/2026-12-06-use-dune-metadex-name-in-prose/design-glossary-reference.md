# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The reader-visible surface: mirrors the renamed corpus through staged reference content with no build-side change. |
| Reference content | `glossary/technical.md` | ADR-0014's staged mirror that carries the renamed glossary, ADR, and spec text into the site. |
| Bootstrap command | `glossary/technical.md` | Named as a kit-owned file that does not mention the adopter — the basis for no kit activity. |
| Kit version file | `glossary/technical.md` | Not bumped: no kit-owned file changes, so ADR-0009's discipline is not triggered. |
| Kit release | `glossary/technical.md` | None results; a defensive bump was rejected because it would scope a release wrong. |
| Kit release gate | `glossary/technical.md` | No archive-time wait: no kit release is involved in this change. |
| Human review gate | `glossary/technical.md` | The implementation PR is presented — link, checks, summary — and merges only on explicit approval. |
