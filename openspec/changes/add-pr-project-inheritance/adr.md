# ADR Review Manifest

- Status: completed
- Review date: 2026-12-22

## Review Summary

ADR review completed for this change.

## In-Force ADRs Reviewed

All eighteen repository-level ADRs (0001–0018) were scanned for supersession edges; none carry `Supersedes` fields, so the full set is in force. Those materially engaged by this change:

- ADR-0003 — fenced-Gherkin single source: governs the spec delta format this change's capability spec follows.
- ADR-0005 — host-conditional scaffolding: the new workflow is GitHub-hosted repo-local automation under this pattern.
- ADR-0008 — kit-layer routing: the workflow lands in `.github/` as repo-local automation; no kit redistribution, no schema fork.
- ADR-0009 / ADR-0010 — kit release discipline: not triggered; the change touches no kit-owned path (`KIT-MANIFEST.yaml` untouched).
- ADR-0011 — unified checkout pin: satisfied vacuously; the workflow performs no checkout.
- ADR-0016 — agent pin gate: not reached; no agent files change.

## New Durable ADRs Created

- `adr/0019-authenticate-project-writes-with-a-repository-secret-pat.md` — the credential strategy for project-writing automation: a repository-secret classic PAT consumed as `GH_TOKEN` in an App-migratable shape, with the fork and attribution trades and the documented upgrade path.
