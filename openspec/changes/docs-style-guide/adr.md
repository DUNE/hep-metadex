# ADR Review Manifest

- Status: completed
- Review date: 2026-12-31

## Review Summary

ADR review completed for this change. No major durable architectural decisions were introduced and no new repository-level ADR files were created.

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
- ADR-0020 — Gate Mermaid rendering hazards with a repo-local lint
- ADR-0021 — Keep self-specs in the published specs directory with the spec index unfiltered

No supersession edges exist; all twenty-one are in force. None is revisited by this change: the guide sits inside ADR-0008's layering as repo-local content-authoring convention (not kit-layer workflow machinery), its pointer rides the merge-guidance surface ADR-0009's release discipline already governs, its page joins the docs tree ADR-0007 builds in place, its self-spec joins the published directory ADR-0021 keeps open, and its examples obey ADR-0020's hazard classes.

## New Durable ADRs Created

None. The maintainer settled the judgment at the design stage (design D7): the change composes existing patterns — governed document, wiring self-spec, explicit pointers, divergence manifest, PATCH release — without introducing a mechanism future changes must honor as architecture. The durable forces are already carried by the artifacts this change lands (the self-spec binds the wiring; the divergence manifest binds the pointer's survival; the kit release discipline binds the distribution), and both named deferrals — promoting the guide to spec-as-source, kit-shipping it to adopters — remain ordinary changes away, requiring no superseding-ADR ceremony to revisit. No in-force ADR diverges.
