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

No supersession edges exist; all seventeen are in force. None is revisited by this change — it is documentation alignment: the design propagates the in-force set's own records (ADR-0001's two channels, ADR-0008's kit-layer routing, ADR-0009's versioned kit releases, ADR-0017's prose naming) into the live prose that drifted from them, and no decision diverges from or extends any record.

## New Durable ADRs Created

- None — no major durable architectural decisions were introduced; the design's choices (D1–D6) are documentation conventions, terminology, and per-change process, recorded in this change's proposal and design instead, per the #24 precedent. The canonical channel-2 name follows the mechanism ADR-0009 already records; the content-routing rule restates ADR-0008's routing in contributor terms; the **self-spec** category is terminology that lands in `glossary/technical.md` per glossary discipline; and the one open mechanism question — whether self-specs belong in the store's published specs directory — is deliberately deferred to its own follow-up issue rather than decided here.
