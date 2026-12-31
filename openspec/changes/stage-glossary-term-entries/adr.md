# ADR Review Manifest

- Status: completed
- Review date: 2026-12-31

## Review Summary

ADR review completed for this change.

## In-Force ADRs Reviewed

- `adr/0001-serve-experiments-via-readonly-store-references.md` — Accepted (store references; unrelated to this change)
- `adr/0002-dune-incubation-with-hsf-endorsement-trigger.md` — Accepted (hosting and endorsement; unrelated)
- `adr/0003-fenced-gherkin-single-source-validation-gate.md` — Accepted (governs how this change's delta spec validates — fenced Gherkin, gated on `valid: true` non-strict; the CLI's step-detection warnings are its recorded known issue)
- `adr/0004-apache-2-license-diverging-from-template-mit.md` — Accepted (license; unrelated)
- `adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md` — Accepted (spec-validation CI as scaffolding; unrelated)
- `adr/0006-python-uv-as-repo-local-maintainer-toolchain.md` — Accepted (owns the maintainer toolchain the transform lands in; it gains no dependency and no runtime)
- `adr/0007-publish-zensical-docs-site-on-github-pages.md` — Accepted (the docs-site pipeline's origin; its boundaries hold — no source changes for the site's sake, staging copies at build time)
- `adr/0008-route-workflow-conventions-to-kit-layers.md` — Accepted (workflow conventions to kit layers; unrelated)
- `adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md` — Accepted (owns the kit release channel; no kit path is touched, so no release follows and the changelog gains no entry for this change)
- `adr/0010-enforce-kit-release-discipline-with-reminder-and-archive-gate.md` — Accepted (kit release discipline; no kit path is touched, so the archive-time gate cannot trigger and the Kit reminder stays green)
- `adr/0011-unify-checkout-action-pin-across-workflows.md` — Accepted (checkout action pin; unrelated)
- `adr/0012-ship-kit-commands-as-kit-owned-files-fetched-from-kit-releases.md` — Accepted (kit commands; unrelated)
- `adr/0013-docs-site-reader-experience-config-only-with-remote-branding.md` — Accepted (the theme configuration the transformed pages keep using; the transform needs no theme change — the default TOC depth surfacing H2 entries was verified against the built site)
- `adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md` — Accepted (the staging-pass ownership this change exercises: sources never edited, staging owns the staged copy's presentation, the strict gate is the tripwire, kit-owned paths never newly staged; its remedy charter — staging-side remedies for link and anchor failures, content fixes for source-format violations — is the distinction the design's malformed-row risk leans on)
- `adr/0015-route-model-pinning-to-adopter-owned-config.md` — Accepted (model pinning; unrelated)
- `adr/0016-enforce-unpinned-kit-agents-with-a-validation-gate.md` — Accepted (unpinned kit agents; unrelated)
- `adr/0017-render-the-project-name-in-prose-keep-the-slug-for-identifiers.md` — Accepted (this change's artifacts render "HEP Metadex" in prose and keep the slug for identifiers)
- `adr/0018-treat-the-in-site-root-set-as-a-parameter-of-the-two-tier-rewrite.md` — Accepted (the in-site root set as a parameter; `glossary/` is already a root — this change adds no root, changes no tier, and revisits nothing the parameter records)
- `adr/0019-authenticate-project-writes-with-a-repository-secret-pat.md` — Accepted (GitHub Project write authentication; unrelated)
- `adr/0020-gate-mermaid-rendering-hazards-with-a-repo-local-lint.md` — Accepted (the Mermaid lint behind the design-stage rule this change's design passed with zero findings)

No ADR carries a `Supersedes` field; all twenty are in force.

## New Durable ADRs Created

- None — no major durable architectural decisions were introduced, and no new repository-level ADR files were created. The glossary presentation transform is the staged-copy presentation ownership ADR-0014 and ADR-0018 already record, exercised on structure and ordering rather than link targets: sources stay canonical with the transform landing in the staged copy only, the staging pass owns the mapping, the strict gate stays the tripwire, and kit-owned paths stay untouched — every ADR-0014 boundary holds unchanged, so a successor ADR would restate an in-force commitment with nothing new to decide, the exact failure mode ADR-0018's rejected "successor ADR per newly staged root" option records. The behavior's normative home is this change's ADDED *Glossary term presentation* requirement, which archives into the live `docs-site` spec. The design's decisions below the ADR bar — the composition order and input-identification rule, the parse contract, the sort key, the normalized-key duplicate check, the H2-plus-mini-table block shape, and the implementation home — are tactical and are recorded in `design.md` only.
