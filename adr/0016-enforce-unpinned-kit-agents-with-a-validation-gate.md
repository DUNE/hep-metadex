# ADR-0016: Enforce unpinned kit agents with a validation gate

## Status

Accepted

## Date

2026-12-05

## Context and Problem Statement

ADR-0015 routed per-task model routing to adopter-owned configuration and left the kit's side of the contract — kit-owned agent files ship without an active `model:` frontmatter pin — enforced by convention only: the warning comments at the placeholder lines and the `harness-model-config` spec scenarios. A frontmatter pin overrides every adopter's project-local **Model pin** and cannot be overridden back without editing the kit-owned file (verified against OpenCode 2.4.4), so a pin reintroduced by a future kit change would ship silently in a **Kit release** and override every adopter's per-task routing before anyone notices. This seam differs from ADR-0010's release-discipline seams: a reintroduced pin is not a cheap review-time catch like a forgotten bump — it reads as an ordinary frontmatter edit, and the harm lands on adopters, where no advisory in this repository is seen — and the archive phase is too late, because the pin reaches `main` at merge and the next release cuts from `main`. Enforcement must also stay out of the kit: `validate.yml` ships to adopters (ADR-0005) whose repositories have no `tools/` directory and choose their own stacks, and the **Maintainer toolchain** stays repo-local (ADR-0006).

## Considered Options

- Validation gate plus release-side refusal: a repo-local, stdlib-only check (the `kit_release_gate.py` pattern) fails when any kit-owned agent file carries an active `model:` frontmatter pin, carried by a new repo-local workflow running on every pull request and push to `main`; the release workflow runs the same check on the version-bump path before publishing — all readers of kit ownership taking it from the `KIT-MANIFEST.yaml` `paths:` block
- Advisory reminder only, the `kit-reminder.yml` pattern (rejected — an advisory only works for misses a reviewer can eyeball; an active pin is indistinguishable at a glance from an ordinary frontmatter edit, and the failure the advisory would name is invisible in this repository — it materializes in adopter sessions)
- Extending the archive-time **Kit release gate** (rejected — archive runs after the pin has merged, so the refusal lands too late to keep the pin out of a release cut, and it couples release containment with pin detection in one CLI contract)
- Wiring the check into the kit-owned `validate.yml` (rejected — it ships to adopters with no `tools/` directory and their own stack choices, so the step fails there or ships as permanently-skipped dead weight; the enforcement change would itself become kit-touching, requiring a **Kit release** to land)
- Shipping lint tooling to adopters (rejected — the kit guards its own shipping boundary; adopter-side validation reaches personal configuration the kit classifies never-touch and cannot usefully inspect)

## Decision Outcome

Chosen option: "validation gate plus release-side refusal", because the pin's harm window is the merge-to-release path: the blocking check belongs at the validation boundary, where every pull request and push to `main` runs it and an active pin fails loudly — the file named, the documented invariant pointed at — while the release workflow's pre-publish step is defense-in-depth against a bypassed or skipped validation run, not a replacement for it. The gate is repo-local maintainer automation — a new `tools/` script (ADR-0006) and a new `.github/` workflow (ADR-0008's host-automation layer), never part of the **Workflow scaffolding** — and it reads kit ownership from the `KIT-MANIFEST.yaml` `paths:` block, so a copy-list change reaches it by construction, extending ADR-0010's single-source rule to a third consumer. The failure message carries a pasteable fix — keep the placeholder commented, pin per-actor models in project-local `opencode.json(c)` — so the remedy is a file edit, not a policy argument. This closes ADR-0015's recorded follow-up: the validation gate its consequences named as the missing enforcement.

### Consequences

- Good, because a reintroduced pin fails loudly at review time — the offending file named, the invariant's documentation pointed at — and cannot ship silently in a **Kit release** even if a validation run was bypassed.
- Good, because the gate extends ADR-0010's enforcement architecture read-side only: a third repo-local mechanism reading the same single-sourced copy list, touching no kit-owned file, so the enforcement change itself requires no **Kit release**.
- Bad, because the push-to-`main` leg catches rather than blocks: only the pull-request leg's required-check setting — GitHub-side policy, not visible in the tree — makes the gate merge-blocking, so a bypassed validation run remains possible in principle and the release-side refusal is a backstop, not a guarantee.
- Bad, because detection is a line-shape rule pinned to the frontmatter shape verified against OpenCode 2.4.4: if a future OpenCode version reads agent model pins from a new location or shape, the detector must be re-verified and extended — the invariant stands, the detector may need work.
- Follow-up: future kit changes that touch agent files dogfood the gate end to end; harness pages for other **agent harnesses** extend `harness-model-config` and inherit the gate unchanged.
