## Context

This repository's prose names its first adopter — the worked example every onboarding document cites — only by its repo slug: a 2026-12-06 survey found 28 slug-matching lines across 10 non-archived markdown files (gitignored `site/` and `.site-src/` excluded), and the project's name, DUNE Metadex, appears nowhere. This change renames the display prose while every functional identifier keeps the slug byte-for-byte; it is presentational end to end — no runtime code path, config, or tooling changes.

Verified facts the design rests on:

- Zero git-tracked non-markdown files contain the slug — no site chrome, no tooling, no config, no kit-owned file; the only non-markdown hits are gitignored build output (`.cache/`, `site/`, `.site-src/`).
- No kit-owned file mentions the adopter — not `docs/intent-prompt-guidelines.md`, not the **bootstrap command** source, not the schemas — so ADR-0009's release discipline is not triggered: no bump, no changelog entry, no release, no gate wait.
- `docs/` builds in place and `glossary/`, `adr/`, and `openspec/specs/` stage into the site's Reference section (ADR-0014), so the rename is reader-visible site-wide with no site-side edit.
- Of the fifteen slug-bearing spec lines, fourteen are Given/When/Then/And identity steps naming the checkout, directory, or working tree; exactly one is a requirement body — and the delta vocabulary expresses requirement bodies, so one delta covers the spec surface.
- ADR-0017's policy already states the general rule — prose renders names, identifiers keep slugs, identity contexts naming machine artifacts by id keep the slug — so applying it to a referenced project is an application, not a new decision.

All seventeen repository ADRs are in force (none supersedes another); the constraining set is ADR-0014 (reference staging), ADR-0003 (fenced-Gherkin validation gate), ADR-0009/0010 (kit release discipline — not triggered, because no kit-owned file changes), and ADR-0017 (the naming policy this change extends to referenced projects).

Stakeholders: documentation readers — HSF evaluators, adopter maintainers, and prospective adopters evaluating the worked example the quick start cites — and the maintainers who own the corpus.

```mermaid
flowchart TD
    corpus["Non-archived markdown corpus<br/>28 slug-matching lines / 10 files<br/>12 renamed (13 occurrences), 16 kept byte-for-byte"] --> site["Documentation site<br/>docs/ in place + staged reference roots (ADR-0014)"]
    site --> readers["Documentation readers<br/>HSF evaluators, adopter maintainers, prospective adopters"]
    delta["Delta spec: adopter-onboarding<br/>requirement body renames to DUNE Metadex<br/>scenario identity steps keep the slug"] --> archive["Archive phase on main<br/>sync applies the delta"]
    archive --> mainspec["Main spec carries the renamed requirement body<br/>no kit release gate (no kit file changed)"]
    outside["Outside the change<br/>adopter's own repository, openspec/changes/archive/**<br/>site output, eic-metadex / sphenix-metadex, all identifiers"] -.-> corpus
```

- Boundaries: the rename touches one surface — the non-archived markdown corpus; the delta spec stays in the specs zone until archive, and nothing flows to the kit channel because no kit-owned file changes.
- The **documentation site** is the reader-visible point: it mirrors the renamed files through ADR-0014's staged **reference content** with no build-side change.
- The main spec changes only at archive: sync applies the delta's MODIFIED requirement, and no **kit release gate** waits because no kit release is involved.
- Assumption: the survey's classification holds at apply time; the audit re-derives counts from the working tree rather than trusting the issue's table.

## Goals / Non-Goals

**Goals:**
- Every display-prose mention of the adopter reads "DUNE Metadex" across the README, `docs/`, the glossary, and the two ADRs, with each ADR's Status, Date, considered options, decision outcome, and consequences unchanged apart from the brand rendering.
- Every identifier keeps `dune-metadex` byte-for-byte: the two PR-link URLs, repo paths, and the fourteen scenario identity steps.
- One delta spec records the requirement-body rename while its scenarios' steps keep, with the rationale preserved so the asymmetry is not re-litigated.
- No kit activity, no site chrome, no non-markdown edits; `openspec/changes/archive/**` and generated site output untouched.
- An execution that is mechanically verifiable — the adjudication is a rule, not a line-by-line memory exercise.

**Non-Goals:**
- The DUNE/dune-metadex repository's own documentation — its tracker owns its slug-versus-name change; this repository's docs do not rename it by proxy.
- Naming `eic-metadex` or `sphenix-metadex` — prospective adopters with no confirmed names.
- Renaming any identifier: the repo slug, URLs, clone paths.
- Site chrome, kit files, workflows, code; new glossary terms ("DUNE Metadex" is a proper noun, not a reusable term); acceptance-runner scaffolding (stays parked with #20 per ADR-0006).
- A new ADR: ADR-0017's policy covers referenced projects; the adr stage records the applicability review with no new record.

## Decisions

### D1: The adjudication inherits #61's three-tier rule, extended to referenced projects
For each occurrence of `dune-metadex` in scope: (1) **identifier syntax keeps** — if it sits in a URL or a repo path (`dune-metadex/openspec/changes`), it stays byte-for-byte. (2) **identity context keeps** — Given/When/Then/And steps naming the checkout, directory, or working tree keep the slug, because the step names the repository at the machine address a visitor or contributor actually checks ("a visitor checks dune-metadex" — the slug is what goes into the browser). (3) **display prose renames** — narrative sentences and link display text name the adopter "DUNE Metadex", including bold link display text (`[**dune-metadex**](…)` becomes `[**DUNE Metadex**](…)`) and the one requirement body. Two sub-rules settle the issue's delegated calls: the glossary's example list renders mixed ("like DUNE Metadex, eic-metadex, or sphenix-metadex" — a name exists for one and not the others), and the `adopter-onboarding` requirement body renames while its scenarios' When-steps keep. Rejected: a fixed line-number allowlist (rots on any edit; the corpus is alive) and a regex-only split (cannot distinguish identity steps from prose with identical surface syntax — exactly the judgment calls).

### D2: Edit timing splits at the OpenSpec boundary
Apply-phase edits cover the seven non-`openspec/` markdown files (README, three `docs/` pages, the glossary, the two ADRs); the main `openspec/specs/adopter-onboarding/spec.md` changes only at archive, when sync applies the delta's MODIFIED requirement (the #61 timing). Rejected: editing the main spec during apply (breaks the delta mechanism — sync would conflict or no-op, and the main spec would diverge from the change that authorizes its edit).

### D3: No kit activity, verified rather than assumed
No kit-owned file mentions the adopter — the ten-file match list contains none — so ADR-0009's discipline is not triggered: no **kit version file** bump, no changelog entry, no **kit release**, no **kit release gate** wait at archive. Rejected: a defensive bump (ADR-0009 bumps only for kit-shipped edits; a release with no kit change would scope the release wrong) and a changelog note (the changelog records kit releases, and there is none).

### D4: Verification is check-first and mechanical, not narrative review
Because the acceptance suite stays unscaffolded (#20 per ADR-0006), this change's loop is doc-lint-shaped, run before and after the renames: (1) a classification audit that re-surveys the working tree, re-derives the counts (never trusting the issue's table), records the expected rename set — file, old → new — and after the edit asserts the keep-list matches byte-for-byte (the two PR-link URLs, the fourteen scenario identity steps, repo paths) and every residual occurrence classifies as identifier or identity step; (2) `openspec validate` on the change and specs gating on `valid: true` non-strict (ADR-0003); (3) the strict Zensical build through `tools/docs_site.py` proving zero invalid links and anchors across the renamed, staged site. Rejected: trusting the survey table (a line moved since 2026-12-06 would silently shift the expected set) and scaffolding a runner for this change (out of scope; #20's charter owns it).

### D5: Zone discipline follows spec-as-source
The specs-zone artifacts (proposal, delta spec, and later design/adr/tasks) commit before code-zone edits begin; the prose renames are code-zone work committed per area; the archive unit (sync) is specs-zone work on `main`. `tasks.md` is zone-neutral and updates alongside either.

### D6: No new glossary terms
The glossary line renames in place like any other prose; "DUNE Metadex" is a proper noun, not a reusable term, and the issue's deliverables close with "nothing else". Rejected: a "DUNE Metadex" glossary row.

## Risks / Trade-offs

- [An over-eager rename touches an identifier] -> the audit's keep-list assertions fail loudly; review the diff file-by-file against D1's tiers.
- [A prose slug survives the rename] -> the post-apply survey must return only identifier and identity-step occurrences; any residual hit is a miss by construction.
- [Staged site copies carry the renamed glossary, ADR, and spec text] -> intended: the mirror is the reader-visible point (ADR-0014); the strict build gates the enlarged site.
- [A later contributor re-litigates the requirement-body/scenario-step asymmetry] -> the delta keeps the scenario steps verbatim and the proposal records the rationale; the rule reads: names the repository at its machine address → keep, names the project as a thing → rename.
- [The adopter's own repository expects a matching rename] -> out of scope by boundary; its tracker owns its own change, run through the same kit and issue form.
- [Validator warnings read as failure] -> the fenced-Gherkin scenario-shape warnings are ADR-0003's accepted known issue, identical for every existing spec; the gate is `valid: true`.

## Migration Plan

Apply in order: (1) commit the specs-zone planning artifacts (zone rules); (2) code-zone, file-by-file per D1: README, `docs/index.md`, `docs/setup.md`, `docs/hsf-affiliation.md`, `glossary/domain.md`, `adr/0001`, `adr/0005`; (3) run the D4 verification battery and keep it green; (4) open the implementation PR from the apply branch, present it at the **human review gate** — link, checks status, change summary — and merge only on explicit approval; (5) archive from `main`: sync applies the delta to the main spec, and the archive commit carries `Closes #81`. There is no **kit release gate** to wait on (D3). Rollback before merge is reverting the branch; identifiers never moved, so no adopter action either way.

## Open Questions

- No in-force ADR is revisited: ADR-0017's policy text already governs prose-versus-identifier rendering generally, and this change applies it to a referenced project — the adr stage records that applicability review with no new record (the settled decision).
- Acceptance-runner wiring for the fenced scenarios stays parked with #20 (ADR-0006); the delta's scenarios follow the accepted fenced style with pending automation.
- The validator's strict mode remains unusable for fenced scenarios (ADR-0003 known issue); the delta adds nothing outside that accepted shape.
