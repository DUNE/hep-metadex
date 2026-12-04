# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Human review gate | `glossary/technical.md` | New term this change defines: the merge-time approval step the `openspec-git-discipline` skill gains before any implementation PR merges to `main`; the row lands during implementation. |
| Workflow scaffolding | `glossary/technical.md` | The replicable kit the skill ships in — why the maintainer's ruling must be codified in the skill to reach adopters. |
| Experiment repository | `glossary/domain.md` | The adopting repositories that install the workflow scaffolding and inherit the gate on their next sync. |
| Issue branch | `glossary/technical.md` | The `<issue-number>-<change-slug>` branch convention the existing gates enforce; unchanged by this change. |
| Kit version file | `glossary/technical.md` | `.metadex-kit`, bumped 1.1.0 → 1.2.0 as this kit-touching change's release trigger. |
| Kit release | `glossary/technical.md` | The 1.2.0 release that cuts when this change merges to `main`. |
| Kit reminder | `glossary/technical.md` | The advisory review-time check that flags kit-path changes without a bump — enforced as usual, unchanged. |
| Kit release gate | `glossary/technical.md` | The archive-time containment check — unchanged, and the existing term the new Human review gate must not be confused with. |
| Maintainer toolchain | `glossary/technical.md` | Untouched by this change — no code, API, or dependency changes. |
