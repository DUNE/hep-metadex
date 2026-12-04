## Context

The `openspec-git-discipline` skill's consent rule — *never create commits, branches, or merges unless the user explicitly asks* — and its Red Flags do not pin down what counts as the ask when an approved task list instructs a merge, and PR #56 merged autonomously on exactly that ambiguity during #48's apply phase. The maintainer's ruling (2026-12-04): an approved task-list step is not authorization; a human reviewer must be offered the review option before every implementation PR merges to `main`, in all scenarios. Unlike the #24 gate amendment — which predates the release machinery — the skill is now a kit-owned path in `KIT-MANIFEST.yaml`'s copy list, so this amendment is kit-touching: it carries the **Kit version file** bump and the `CHANGELOG.md` entry in the same change, and the divergence manifest's role is the replication discipline for the whole family (ADR-0009), with the **Kit reminder** and the archive-time **Kit release gate** enforcing the release (ADR-0010).

In-force ADRs (verified: all fourteen accepted, none superseded): ADR-0003 (fenced Gherkin as the single scenario source, `valid: true` non-strict gate) governs this change's delta-spec format; ADR-0008 routes agent-triggered discipline to the skills layer — the gate's carrier; ADR-0009 and ADR-0010 (versioned **kit releases** and their discipline) make the amendment a release-driving change and govern the bump, the changelog entry, and archive-time containment; ADR-0001's two channels carry the amended skill outward to adopters. No in-force ADR is revisited.

Stakeholders: repository maintainers — the human reviewers the gate exists to offer the review option (primary); contributors and agents running apply workflows, whose merge step now stops for approval; adopting **experiment repositories**, which inherit a materially stricter agent behavior on their next scaffolding sync.

```mermaid
flowchart TD
    plan["Planning on 57-…-gate-before-implementation-pr-merge:<br/>proposal → specs → design → adr → tasks"]
    ppr["Planning PR → merge to main<br/>(after-propose ask-first offer, unchanged)"]
    impl["Apply on 57-apply-…, cut from main<br/>after the planning merge (unchanged)"]
    open["Open the implementation PR; checks run"]
    gate["HUMAN REVIEW GATE (new): present the PR —<br/>link, checks status, change summary —<br/>wait for explicit merge-time approval"]
    merge["Merge to main — only on that approval"]
    arc["Archive from main (gates unchanged)"]
    skill["openspec-git-discipline skill<br/>(three amended gates, consent pin,<br/>task-list authoring note)"]
    adopt["Experiment repositories<br/>(inherit via kit release 1.2.0)"]
    plan --> ppr --> impl --> open --> gate --> merge --> arc
    skill -.->|"gates the implementation merge"| gate
    skill ==>|"kit release channel (ADR-0009)"| adopt
```

- Boundaries: the **Human review gate** sits between *implementation PR open with checks reported* and *merge*; the planning-PR ask-first flow, the apply gate, and the archive gates are untouched, and the archive metadata commit keeps its documented exception.
- The skill is the single kit-owned carrier, loaded at both moments that matter — propose (when `tasks.md` is authored) and apply (when the merge step executes); the `AGENTS.md` pointer is the surface for sessions that never load the skill.
- Assumption: *merge-time approval* means approval given after the gate's presentation — a merge command that arrives before any presentation triggers the presentation, not the merge (D2).
- House convention noted: plain-Mermaid `flowchart`, lightweight C4-inspired — the established diagram style of prior designs and `docs/usage.md`.

## Goals / Non-Goals

**Goals:**
- Add the **Human review gate** to `.agents/skills/openspec-git-discipline/SKILL.md` with exact wording: a Gates-table row, a Required Checks block, and the presentation language (D1).
- Sharpen the skill's core rule and Red Flags so an approved task-list merge step is explicitly not the ask (D2, D3).
- Carry the task-list authoring alignment in the skill: future changes' `tasks.md` phrase the implementation-PR step as open-and-gate (D4).
- Record the full amendment surface in `docs/maintainer.md`: the skill's divergence-manifest row and drift-impact entry (D5, D6), and the `AGENTS.md` row's pointer lines (D7).
- Add the `AGENTS.md` one-line pointer (D8) and the **Human review gate** glossary row (D9).
- Land the kit release: `.metadex-kit` 1.2.0 and the `CHANGELOG.md` "Added" entry in the same change (D10).

**Non-Goals:**
- No GitHub-side enforcement — branch protection or required-review settings are out of scope by the issue's ruling; the gate is agent behavior.
- No change to the phase sequence, the apply gate, the archive gates, the planning-PR ask-first flow, or `docs/usage.md` — the lifecycle's shape (two merge gates) is unchanged; the gate changes *who authorizes* merge 2, not the flow.
- No repo-level ADR — settled at planning; the change-local `adr.md` manifest records the decision, per the #24 precedent.
- No retroactive action on PR #56; it stands as merged.
- No acceptance-runner scaffolding — no runnable target exists for these process scenarios; verification is content-rubric checks (validation plus scripted sweeps), per the #24 precedent.

## Decisions

### D1: The gate's exact wording — a Gates row, a Required Checks block, and presentation language
Gates-table row (placed between "Before apply" and "Before archive", the moment it occurs): *Before the implementation merge — Present the implementation PR — link, checks status, change summary — and wait for explicit merge-time user approval. A task-list instruction to merge is not that approval; the gate exempts no change type.*
Required Checks gains a parallel block: *Before the implementation merge: 1. Confirm the PR's checks status. 2. Present the PR — link, checks status, change summary. 3. Wait for explicit merge-time approval (a checked task step is not approval). 4. Merge only on that approval.*
And the skill's "Use this language" pattern gains the presentation template: *The implementation PR is ready for review: \<link\>. Checks: \<status\>. Summary: \<one-line change summary\>. I will not merge it without your go-ahead — a task-list step is not approval.*

*Alternatives:* folding the gate into the existing "Before archive" row (rejected — that gate's precondition is *implementation already merged*; the review gate happens before the merge and is a different moment); a Red Flag only, no gate row (rejected — flags catch violations, gates state policy; #56 showed the missing piece is a stated gate); no presentation template (rejected — the #56 failure was precisely an unoffered review option; the template makes the offer concrete).

### D2: Core-rule sharpening — approval is valid only after the presentation
The core rule's final sentence becomes: *Never create commits, branches, or merges unless the user explicitly asks — and for an implementation PR merge, the ask is valid only as explicit, merge-time approval given after the gate's presentation; an approved task-list step is not the ask.*
This settles both delegated edge semantics: an unprompted explicit merge command triggers the presentation first (approval before presentation would reopen the exact ambiguity this change closes — a standing instruction is the task-list failure's shape); and red checks carry no separate rule — the gate presents the checks status truthfully and the approval decision, like the merge, belongs to the human reviewer the gate exists to serve.

*Alternatives:* counting a pre-emptive merge command as approval (rejected — re-creates the ambiguity; the issue's rule says *presented … first*); a hard no-merge-while-red rule (rejected — over-decides; the gate's purpose is informed human authorization, not a checks policy); sharpening the rule for commits and branches too (rejected — the ambiguity the maintainer ruled on is merge-specific; widening invites unintended consent restrictions).

### D3: A new Red Flag, atomic and greppable
Add: *Merging an implementation PR on a task-list step's authority, or without presenting it and waiting for merge-time approval.*

*Alternatives:* amending the existing "Auto-committing, branching, or merging without explicit user approval" flag in place (rejected — each flag stays atomic and independently diffable, the #24 D7 rationale; the new flag names the specific #56 shape); no new flag (rejected — the existing flag's wording is exactly what failed to pin the case).

### D4: Task-list authoring alignment as a short skill section
A new section after Required Checks: *Authoring task lists — When a change's `tasks.md` is authored, phrase the implementation-PR step as open-and-gate: open the PR, then present it at the gate. Merging is the user-gated step — never write a pre-authorized "Merge the implementation PR" item.*

*Alternatives:* a bullet inside the gate row (rejected — the row states the gate; authoring guidance is a different act at a different moment, and the row is already at capacity); the schema's tasks instruction (rejected — mixes repo git policy into generic artifact-structure guidance; the grill settled on the skill as the single carrier); `docs/intent-prompt-guidelines.md` (rejected — that doc covers intent prompts and issues, not `tasks.md` authoring).

### D5: Divergence-manifest skill row records the full amendment surface
The `.agents/skills/openspec-git-discipline/` row's Divergence cell becomes: *Three amended gates — "Before propose" and "After propose" require the `<issue-number>-<change-slug>` **issue branch** cut from `main` before a change's first commit; "Before the implementation merge" requires the **Human review gate** — plus the consent-rule sharpening (a task-list merge step is not the ask), a matching Red Flag, and the task-list authoring note*. The Reason cell keeps the fork marker and adds the gate's policy: *standing policy that change work reaches `main` only by pull-request merge and implementation merges only on merge-time human approval — **this is a fork of a vendored skill***.

*Alternatives:* recording only the third gate (rejected — a sync recovery that re-applies the gates but drops the consent pin recreates the #56 ambiguity; the council review caught this undercount); one generic "amended" cell naming no gates (rejected — the row must stay specific enough to re-apply without reading the skill's history).

### D6: Drift-impact entry extended to the same surface
The vendored-skill-fork bullet becomes: *a template sync that overwrites this directory silently reverts the three amended gates, the consent-rule sharpening, and the task-list authoring note. Hand-merge upstream changes into the skill and re-apply the entire amendment surface after any sync.*

*Alternatives:* keeping "the two amended gates" and relying on D5's row (rejected — the drift entry is the recovery procedure's home; it must name what to re-apply); generalizing into a shared all-forks bullet (rejected — per-fork bullets keep each recovery specific and greppable, the #24 D5 rationale).

### D7: The AGENTS.md manifest row records its pointer lines
The `AGENTS.md` row's Divergence cell becomes: *Project-specific contributor guidance: the `docs/intent-prompt-guidelines.md` pointer, the **issue branch** convention, and the **Human review gate** line — re-apply every pointer after a template sync*. This also fixes the pre-existing undercount: the issue-branch bullet (#24) was never recorded in the row.

*Alternatives:* leaving the row as the intent-prompt pointer only (rejected — the new gate line would be unrecorded drift, the same blind spot the council review flagged); splitting AGENTS.md into one row per bullet (rejected — one file, one row; the cell enumerates its lines).

### D8: AGENTS.md gains a sixth bullet, not an amendment of existing bullets
*The agent never merges an implementation PR on a task-list step's authority: it presents the PR — link, checks status, change summary — and waits for explicit merge-time approval; enforced by the openspec-git-discipline skill.*

*Alternatives:* appending to the existing openspec-git-discipline bullet (rejected — each rule stays atomic and independently diffable, the #24 D7 rationale); amending the issue-branch bullet to cover merges (rejected — different rule, different failure mode; the #56 incident deserves its own greppable line).

### D9: The glossary row, scoped against the neighboring gates
`glossary/technical.md` gains: ***Human review gate** — The merge-time approval step in the `openspec-git-discipline` skill: before any implementation PR merges to `main`, the agent presents the PR's link, checks status, and change summary, and waits for explicit user approval; a task-list instruction to merge is not that approval. Use when: referring to the gate on implementation-PR merges, in the skill or its kit-installed copies. Avoid: confusing with the **Kit release gate** (archive-time release containment), the **Kit reminder** (advisory review-time check), or the lifecycle's two merge-gate checkpoints in `docs/usage.md`.*

*Alternatives:* "Review gate" (rejected — blurs into the **Kit reminder**'s review-time territory); "Merge gate" (rejected — collides with `docs/usage.md`'s merge-gate 1/2 diagram labels); no glossary row (rejected — the repo's glossary discipline gives every spec-introduced term a row, and the term recurs across skill, spec, `AGENTS.md`, and changelog).

### D10: Kit release 1.2.0 lands inside this change
`.metadex-kit`'s `version:` line edits in place to `1.2.0` (the `cli:` pin stays 1.16.0; the file's header says nothing appends to it). `CHANGELOG.md` gains `## [1.2.0] - <apply-time date>` under Added, referencing (#57), stating plainly: the **Human review gate** in the `openspec-git-discipline` skill — adopter agents stop before every implementation PR merge and present it for merge-time human approval; a task-list merge step is never authorization; the change applies to every change type. The release cuts when the change merges to `main` (ADR-0009); the **Kit reminder** stays silent because the bump rides the same diff; the **Kit release gate** passes at archive once the release publishes.

*Alternatives:* 1.1.1 patch (rejected — settled at planning: a new gate is new kit behavior, "Added", and adopters should see the behavior change at a glance); a separate release-driving change (rejected — the discipline requires bump and entry in the same change as the kit edit).

## Risks / Trade-offs

- [Adopters inherit a hard stop before implementation merges, shipped as a MINOR] -> the changelog entry states the behavior plainly; adopters wanting autonomous merges record an intentional divergence from the kit-owned skill, the manifest class rule's designed escape.
- [A naive template sync silently reverts the amendment surface] -> D5/D6 record the full surface with the hand-merge/re-apply recovery; `openspec validate` catches structural damage only, so the sync procedure's diff review remains the real guard.
- [Agents that never load the skill miss the gate] -> D8's `AGENTS.md` pointer surfaces it in every session; still soft — human review catches violations, and GitHub-side enforcement is out of scope by the issue's ruling.
- [The gate is process discipline, not mechanical prevention — ADR-0010's lesson] -> an archive or apply that skips the gate violates the spec'd process; nothing but process stops it, and the issue deliberately rules hard enforcement out of scope.
- [Presentation friction: a pre-emptive merge command gets one extra turn] -> accepted deliberately (D2): approval is valid only after the presentation — the reading that closes the #56 ambiguity; the cost is one question.
- [Future task lists regress to "Merge the implementation PR" wording] -> D4's authoring note rides the skill into every propose; this change's own `tasks.md` dogfoods the open-and-gate phrasing, and its own implementation PR is the first through the gate.

## Migration Plan

Planning (this change) lands as specs-zone commits on `57-require-human-review-gate-before-implementation-pr-merge`, merged before apply starts. Apply runs on `57-apply-require-human-review-gate-before-implementation-pr-merge` cut from `main` after the planning merge; every edit is code-zone (outside `openspec/`), grouped as conventional commits with the `(#57)` suffix:

1. Amend `.agents/skills/openspec-git-discipline/SKILL.md` — the gate row, the Required Checks block, the presentation language, the core-rule sharpening, the new Red Flag, the authoring section (D1–D4).
2. Update `docs/maintainer.md` — the skill's manifest row, the drift-impact bullet, the `AGENTS.md` row (D5–D7).
3. Add the `AGENTS.md` bullet (D8) and the `glossary/technical.md` row (D9).
4. Bump `.metadex-kit` to 1.2.0 and add the `CHANGELOG.md` section (D10).
5. Verify: `openspec validate require-human-review-gate-before-implementation-pr-merge --type change` reports `valid: true` (non-strict per ADR-0003); scripted sweeps confirm each surface (gate row, checks block, core-rule sentence, Red Flag, authoring section, both manifest rows, the drift bullet, the `AGENTS.md` bullet, the glossary row, the version line, the changelog section); the issue's four rules are checked one by one; the **Kit reminder** posts no advisory on the implementation PR (the bump rides the diff).
6. Present this change's own implementation PR at the gate and merge only on merge-time approval — the dogfood.

*Rollback:* revert the apply-branch commits; nothing touches stored specs until the archive-time sync, and an unmerged 1.2.0 bump cuts no release.

## Open Questions

- **ADR granularity (adr stage decides):** the settled intent is no repo-level ADR — a contributor-workflow ruling recorded on durable surfaces (skill, spec, `AGENTS.md`, changelog) follows the #24 precedent, and the change-local `adr.md` manifest records the review. No in-force ADR is superseded; ADR-0008's skills-layer routing is followed, not revisited.
- **Acceptance automation (tasks stage decides):** no runnable target exists for an acceptance runner to boot, and the acceptance `stack:` key stays unset until one does — the delta scenarios verify as content-rubric checks (the validation gate plus scripted sweeps over the edited surfaces), mirroring the #24 and uv-toolchain precedents.
