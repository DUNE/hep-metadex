# ADR Review Manifest

- Status: completed
- Review date: 2026-12-30

## Review Summary

ADR review completed for this change.

## In-Force ADRs Reviewed

- `adr/0001-serve-experiments-via-readonly-store-references.md` — Accepted
- `adr/0002-dune-incubation-with-hsf-endorsement-trigger.md` — Accepted
- `adr/0003-fenced-gherkin-single-source-validation-gate.md` — Accepted (governs how this change's delta spec validates — fenced Gherkin, non-strict)
- `adr/0004-apache-2-license-diverging-from-template-mit.md` — Accepted
- `adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md` — Accepted
- `adr/0006-python-uv-as-repo-local-maintainer-toolchain.md` — Accepted (owns the maintainer toolchain the staging pass lives in)
- `adr/0007-publish-zensical-docs-site-on-github-pages.md` — Accepted (the pipeline's origin; its boundaries hold, its link handling already extended by ADR-0014 and ADR-0018)
- `adr/0008-route-workflow-conventions-to-kit-layers.md` — Accepted
- `adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md` — Accepted (owns the kit release channel the changelog records; no kit path is touched, so no release follows and the changelog gains no entry for this change)
- `adr/0010-enforce-kit-release-discipline-with-reminder-and-archive-gate.md` — Accepted (no kit path is touched, so the archive-time gate cannot trigger)
- `adr/0011-unify-checkout-action-pin-across-workflows.md` — Accepted
- `adr/0012-ship-kit-commands-as-kit-owned-files-fetched-from-kit-releases.md` — Accepted
- `adr/0013-docs-site-reader-experience-config-only-with-remote-branding.md` — Accepted (the theme configuration the enlarged site keeps using)
- `adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md` — Accepted (the **two-tier link rewrite** decision this change exercises; its rule and every boundary hold unchanged for the second single-file root)
- `adr/0015-route-model-pinning-to-adopter-owned-config.md` — Accepted
- `adr/0016-enforce-unpinned-kit-agents-with-a-validation-gate.md` — Accepted
- `adr/0017-render-the-project-name-in-prose-keep-the-slug-for-identifiers.md` — Accepted (this change's artifacts render "HEP Metadex" in prose and keep the slug for identifiers)
- `adr/0018-treat-the-in-site-root-set-as-a-parameter-of-the-two-tier-rewrite.md` — Accepted (the anchor: the in-site root set is a parameter of the **two-tier link rewrite**, so CHANGELOG.md joins as an ordinary change carrying its own spec delta and justification, not an ADR revision)
- `adr/0019-authenticate-project-writes-with-a-repository-secret-pat.md` — Accepted (GitHub Project write authentication; unrelated to this change)
- `adr/0020-gate-mermaid-rendering-hazards-with-a-repo-local-lint.md` — Accepted (the Mermaid lint behind the design-stage rule this change's design passed with zero findings)

No ADR carries a `Supersedes` field; all twenty are in force.

## New Durable ADRs Created

- None — no major durable architectural decisions were introduced, and no new repository-level ADR files were created. This change is precisely the ordinary root addition ADR-0018's consequences paragraph names: the second single-file **in-site root** joins by the parameter ADR-0018 already records — the root set is a parameter of the **two-tier link rewrite**, each addition an ordinary change against it — so the durable decision is already in force and a successor ADR would restate it with nothing new to decide, the exact failure mode ADR-0018's rejected "successor ADR per newly staged root" option records. The design's decisions below the ADR bar — the positioned flat-entry nav table, the two glossary row amendments, the built-HTML spot-check extension — are tactical and are recorded in `design.md` only.
