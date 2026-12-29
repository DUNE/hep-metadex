# ADR Review Manifest

- Status: completed
- Review date: 2026-12-29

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
- ADR-0016 — Enforce unpinned kit agents with a validation gate
- ADR-0017 — Render the project name in prose, keep the slug for identifiers
- ADR-0018 — Treat the in-site root set as a parameter of the two-tier rewrite
- ADR-0019 — Authenticate GitHub Project writes with a repository-secret PAT, consumed App-migratably

No supersession edges exist; all nineteen are in force. None is revisited by this change.

## New Durable ADRs Created

- [ADR-0020: Gate Mermaid rendering hazards with a repo-local lint](../../../adr/0020-gate-mermaid-rendering-hazards-with-a-repo-local-lint.md) — extends ADR-0010/ADR-0016's enforcement architecture with a fourth repo-local mechanism: a stdlib-only, report-only content lint at the validation boundary, blocking on every pull request and push to `main`, scanning the whole markdown corpus (widened from `openspec/` to `docs/` and `README.md`), with the latent corpus findings normalized in the landing change and a design-stage authoring rule in `openspec/config.yaml` as the front line.
