# Glossary Reference

| Term | Source Glossary | Context |
| --- | --- | --- |
| Documentation site | `glossary/technical.md` | The system whose staging pass the tasks extend; the strict build is the verification boundary throughout. |
| Reference content | `glossary/technical.md` | Defined by this change; task 4.2 lands the row in `glossary/technical.md`. The staged set tasks 1–3 build and task 6.3 sweeps. |
| Two-tier link rewrite | `glossary/technical.md` | Defined by this change; task 4.2 lands the row in `glossary/technical.md`. The resolver behavior tasks 1.1–1.2 implement. |
| Maintainer toolchain | `glossary/technical.md` | Where the staging pass and its unit tests live; the toolchain's shape and Zensical pin stay unchanged. |
| Workflow scaffolding | `glossary/technical.md` | Protected by the task 5.3 change-scope sweep: no kit path is edited or newly staged. |
| Kit release | `glossary/technical.md` | Not triggered: task 6.3 confirms the kit reminder stays green with no `.metadex-kit` bump. |
| Org-neutral | `glossary/domain.md` | Property task 6.3 verifies: docs sources keep their relative `../` links. |
| Issue branch | `glossary/domain.md` | Task 6.1's apply-branch/PR flow rides the change's issue branch discipline. |
