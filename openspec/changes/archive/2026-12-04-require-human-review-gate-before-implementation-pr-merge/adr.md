# ADR Review Manifest

- Status: completed
- Review date: 2026-12-04

## Review Summary

ADR review completed for this change. The design's decisions were assessed against the ADR bar — long-term architectural commitment, effect on future changes, not already captured by an in-force ADR. None qualified. The underlying ruling (an approved task-list step is not merge authorization; every implementation PR merge requires explicit, merge-time human approval, presented first) is a contributor-workflow consent rule, not an architectural commitment: it chooses no technology, boundary, or contract — the carrier question is already settled by ADR-0008's routing rule (agent-triggered discipline lives in the skills layer), and the issue itself rules GitHub-side enforcement out of scope. The ruling is durably recorded on surfaces that persist across changes: the amended `openspec-git-discipline` skill, the **Human review gate** requirements in the `change-branching` spec delta, `AGENTS.md`'s pointer line, and the `CHANGELOG.md` 1.2.0 entry. The kit-release mechanics (bump, changelog entry, archive-time containment) are ADR-0009 and ADR-0010's existing requirements in action, not new decisions. D1–D10 are tactical wording and placement decisions, covered by the design. The design's open question on ADR granularity is resolved per the settled planning decision: no new repository-level ADR, following the #24 precedent — the same ruling shape as the issue-branch policy, which recorded its decision change-locally. No in-force ADR is superseded.

## In-Force ADRs Reviewed

- `adr/0001-serve-experiments-via-readonly-store-references.md` — the two channels; the amended skill travels the **workflow scaffolding** channel to adopters, unchanged by this decision.
- `adr/0002-dune-incubation-with-hsf-endorsement-trigger.md` — hosting roadmap; untouched.
- `adr/0003-fenced-gherkin-single-source-validation-gate.md` — governs this change's delta-spec format and the `valid: true` verification gate; untouched.
- `adr/0004-apache-2-license-diverging-from-template-mit.md` — the recorded-divergence discipline the updated manifest rows follow.
- `adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md` — the kit-distribution precedent; this change's amendment rides the same channel.
- `adr/0006-python-uv-as-repo-local-maintainer-toolchain.md` — **maintainer toolchain**; untouched (no code or dependency changes).
- `adr/0007-publish-zensical-docs-site-on-github-pages.md` — **documentation site**; untouched (the staging pass picks up the new glossary row as existing behavior).
- `adr/0008-route-workflow-conventions-to-kit-layers.md` — the routing rule that settles the gate's carrier: agent-triggered discipline lives in the skills layer; followed, not revisited.
- `adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md` — makes this kit-touching amendment a release-driving change; the 1.2.0 bump and changelog entry follow it.
- `adr/0010-enforce-kit-release-discipline-with-reminder-and-archive-gate.md` — the **Kit reminder** and archive-time **Kit release gate** enforce the release; its lesson (process discipline is not mechanical prevention) is recorded as a design risk.
- `adr/0011-unify-checkout-action-pin-across-workflows.md` — workflow pinning; untouched.
- `adr/0012-ship-kit-commands-as-kit-owned-files-fetched-from-kit-releases.md` — kit command distribution; untouched (no command changes).
- `adr/0013-docs-site-reader-experience-config-only-with-remote-branding.md` — docs-site reader experience; untouched.
- `adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md` — reference-content staging; untouched (the new glossary row stages as existing behavior).

## New Durable ADRs Created

- None — no major durable architectural decisions were introduced; the **Human review gate** ruling is recorded on the amended skill, the `change-branching` spec delta, `AGENTS.md`, and the `CHANGELOG.md` 1.2.0 entry instead, per the #24 precedent.
