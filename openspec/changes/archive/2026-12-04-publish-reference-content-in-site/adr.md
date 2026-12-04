# ADR Review Manifest

- Status: completed
- Review date: 2026-11-28

## Review Summary

ADR review completed for this change.

## In-Force ADRs Reviewed

- `adr/0001-serve-experiments-via-readonly-store-references.md` — Accepted
- `adr/0002-dune-incubation-with-hsf-endorsement-trigger.md` — Accepted
- `adr/0003-fenced-gherkin-single-source-validation-gate.md` — Accepted (governs how this change's delta spec validates)
- `adr/0004-apache-2-license-diverging-from-template-mit.md` — Accepted
- `adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md` — Accepted
- `adr/0006-python-uv-as-repo-local-maintainer-toolchain.md` — Accepted (owns the toolchain the staging pass lives in)
- `adr/0007-publish-zensical-docs-site-on-github-pages.md` — Accepted (the live constraint set this change extends; its single-tier rewrite rule is revised by ADR-0014, every other boundary holds)
- `adr/0008-route-workflow-conventions-to-kit-layers.md` — Accepted
- `adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md` — Accepted
- `adr/0010-enforce-kit-release-discipline-with-reminder-and-archive-gate.md` — Accepted (no kit path is touched, so no kit release follows)
- `adr/0011-unify-checkout-action-pin-across-workflows.md` — Accepted
- `adr/0012-ship-kit-commands-as-kit-owned-files-fetched-from-kit-releases.md` — Accepted
- `adr/0013-docs-site-reader-experience-config-only-with-remote-branding.md` — Accepted (the theme configuration and sectioned navigation the Reference section designs into)

No ADR carries a `Supersedes` field; all thirteen are in force.

## New Durable ADRs Created

- `adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md` — records the decision to stage the four reference roots in-site and resolve out-of-tree docs links through the two-tier rewrite (in-site-root targets become staged site pages; remaining root artifacts stay absolute GitHub URLs). It revises ADR-0007's single-tier rewrite rule in place of that ADR — following the revision-not-supersession pattern ADR-0007 set with ADR-0002 and ADR-0013 set with ADR-0007, since ADR-0007's other boundaries remain live constraints — and supersedes nothing on the graph. Design decisions below the ADR bar (mirrored `reference/` URL layout, canonical-artifact archive depth, derived Reference navigation, Gherkin-fence handling, the staging-side remedy charter) are tactical and are recorded in `design.md` only.
