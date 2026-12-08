# ADR Review Manifest

- Status: completed
- Review date: 2026-12-07

## Review Summary

ADR review completed for this change.

## In-Force ADRs Reviewed

- `adr/0001-serve-experiments-via-readonly-store-references.md` — Accepted
- `adr/0002-dune-incubation-with-hsf-endorsement-trigger.md` — Accepted
- `adr/0003-fenced-gherkin-single-source-validation-gate.md` — Accepted (governs how this change's delta spec validates)
- `adr/0004-apache-2-license-diverging-from-template-mit.md` — Accepted
- `adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md` — Accepted
- `adr/0006-python-uv-as-repo-local-maintainer-toolchain.md` — Accepted (owns the maintainer toolchain the staging pass lives in)
- `adr/0007-publish-zensical-docs-site-on-github-pages.md` — Accepted (the pipeline's origin; its boundaries hold, and its rewrite rule was already revised by ADR-0014)
- `adr/0008-route-workflow-conventions-to-kit-layers.md` — Accepted
- `adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md` — Accepted
- `adr/0010-enforce-kit-release-discipline-with-reminder-and-archive-gate.md` — Accepted (no kit path is touched, so no kit release follows and the archive-time gate cannot trigger)
- `adr/0011-unify-checkout-action-pin-across-workflows.md` — Accepted
- `adr/0012-ship-kit-commands-as-kit-owned-files-fetched-from-kit-releases.md` — Accepted
- `adr/0013-docs-site-reader-experience-config-only-with-remote-branding.md` — Accepted (the theme configuration the enlarged site keeps using)
- `adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md` — Accepted (the decision this change extends: its two-tier rule and every boundary hold unchanged for a single-file root)
- `adr/0015-route-model-pinning-to-adopter-owned-config.md` — Accepted
- `adr/0016-enforce-unpinned-kit-agents-with-a-validation-gate.md` — Accepted
- `adr/0017-render-the-project-name-in-prose-keep-the-slug-for-identifiers.md` — Accepted (this change's artifacts render "HEP Metadex" in prose and keep the slug for identifiers)

No ADR carries a `Supersedes` field; all seventeen are in force.

## New Durable ADRs Created

- `adr/0018-treat-the-in-site-root-set-as-a-parameter-of-the-two-tier-rewrite.md` — records the ruling the issue delegates to this stage: the staged-root set is a parameter of ADR-0014's **two-tier link rewrite** rather than part of its substance, and an **in-site root** may be a single repository file, not only a directory tree; CONTRIBUTING.md joins as the first single-file root. The ADR extends ADR-0014 without superseding it, following the revision-not-supersession pattern of the docs-site ADR line, and it anchors the future root-artifact decisions (README, LICENSE, CHANGELOG) as ordinary changes that each carry their own issue-scoped decision. Design decisions below the ADR bar — the file entry's exact-match table semantics, the generalized matcher and its guard, the trailing-slash directory-target rule, the ordered generated navigation sections, apply-time spot checks — are tactical and are recorded in `design.md` only.
