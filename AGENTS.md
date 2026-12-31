# AGENTS.md

- For OpenSpec propose/apply/verify/archive workflows, use the local `openspec-git-discipline` skill to enforce proposal commits before apply and merge-before-archive discipline.
- When crafting intent prompts for `/opsx-new` or `/opsx-propose`, follow `docs/intent-prompt-guidelines.md`: name the receiving actor, state observable rules, and declare deliverables and out-of-scope so the pipeline does not generate unrequested implementation.
- When opening issues, follow the intent-material template in `docs/intent-prompt-guidelines.md` (the `.github/ISSUE_TEMPLATE/change.yml` form pre-fills it), so each issue is ready-to-paste intent material for the change workflows.
- When writing or editing docs pages, follow `docs/style-guide.md`.
- Commits use conventional format and reference their change's issue number as a `(#N)` subject suffix; `Closes #N` appears only in the archive-phase commit, since one issue tracks a change's entire lifecycle.
- Every new change cuts an `<issue-number>-<change-slug>` branch from `main` before its first commit; change work reaches `main` only by pull-request merge — enforced by the openspec-git-discipline skill.
- The agent never merges an implementation PR on a task-list step's authority: it presents the PR — link, checks status, change summary — and waits for explicit merge-time approval; enforced by the openspec-git-discipline skill.
