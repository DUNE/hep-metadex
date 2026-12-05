# ADR Review Manifest

- Status: completed
- Review date: 2026-12-05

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
- ADR-0010 — Enforce kit release discipline with reminder and archive gate
- ADR-0011 — Unify checkout action pin across workflows
- ADR-0012 — Ship kit commands as kit-owned files fetched from kit releases
- ADR-0013 — Docs-site reader experience is config-only with remote branding
- ADR-0014 — Stage reference content in the site with two-tier link rewrite
- ADR-0015 — Route model pinning to adopter-owned configuration

No supersession edges exist; all fifteen are in force. None is revisited by this change.

## New Durable ADRs Created

- [ADR-0016: Enforce unpinned kit agents with a validation gate](../../../adr/0016-enforce-unpinned-kit-agents-with-a-validation-gate.md) — extends ADR-0010's enforcement architecture with a third repo-local mechanism: a validation-boundary gate that fails on active `model:` frontmatter pins in kit-owned agent files, carried by a repo-local workflow on every pull request and push to `main`, backed by a release-side refusal on the version-bump path; closes ADR-0015's recorded follow-up.
