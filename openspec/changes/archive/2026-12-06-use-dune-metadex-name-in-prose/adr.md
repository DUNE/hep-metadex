# ADR Review Manifest

- Status: completed
- Review date: 2026-12-06

## Review Summary

ADR review completed for this change.

## In-Force ADRs Reviewed

- ADR-0001 — Serve experiments through read-only store references and template-installed scaffolding
- ADR-0002 — Incubate the OpenSpec Store in the DUNE organization with HSF endorsement as the affiliation trigger
- ADR-0003 — Gate spec validation on valid with fenced Gherkin as the single scenario source
- ADR-0004 — Adopt Apache-2.0, diverging from the template's MIT
- ADR-0005 — Distribute the spec-validation workflow as host-conditional workflow scaffolding
- ADR-0006 — Adopt Python and uv as the repo-local maintainer toolchain
- ADR-0007 — Publish the documentation site with Zensical on GitHub Pages, built from docs/ in place
- ADR-0008 — Route workflow conventions to kit layers, with the intent-driven schema fork deferred to explicit triggers
- ADR-0009 — Distribute the workflow scaffolding as versioned kit releases
- ADR-0010 — Enforce kit release discipline with an advisory reminder and an archive gate
- ADR-0011 — Unify the actions/checkout pin across the repository's workflows at the newest major
- ADR-0012 — Ship kit commands as kit-owned files fetched from kit releases
- ADR-0013 — Keep the docs site reader experience config-only with remotely referenced branding
- ADR-0014 — Stage reference content in-site with a two-tier out-of-tree link rewrite
- ADR-0015 — Route model pinning to adopter-owned configuration
- ADR-0016 — Enforce unpinned kit agents with a validation gate
- ADR-0017 — Render the project name in prose while every identifier keeps the repo slug

No supersession edges exist; all seventeen are in force. None is revisited by this change — the rename extends ADR-0017's policy to how this repository's prose names a referenced project (the adopter), which the policy's general rule already covers: prose renders names, identifiers keep slugs, and identity contexts naming machine artifacts by id keep the slug. Two reviewed records (ADR-0001, ADR-0005) take brand-rendering-only edits at three prose lines; their Status, Date, considered options, decision outcome, and consequences are unchanged apart from that rendering. ADR-0009/0010's release discipline is assessed and not triggered: no kit-owned file changes, so no bump, changelog entry, release, or gate wait results.

## New Durable ADRs Created

- None - no major durable architectural decisions were introduced. The applicability of ADR-0017's naming policy to referenced projects is an application of the in-force rule, recorded in this change's design (D1, Open Questions); a new record would duplicate the live commitment.
