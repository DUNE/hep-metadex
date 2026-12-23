# ADR Review Manifest

- Status: completed
- Review date: 2026-12-22

## Review Summary

ADR review completed for this change.

## In-Force ADRs Reviewed

All nineteen repository-level ADRs (0001–0019) were scanned for supersession edges; none carry `Supersedes` fields, so the full set is in force. Those materially engaged by this change:

- ADR-0003 — fenced-Gherkin single source: governs both spec delta files this change carries.
- ADR-0005 / ADR-0008 — host-conditional, kit-routed automation: both new workflows land in `.github/` as repo-local maintainer automation; no kit redistribution, no schema fork.
- ADR-0006 — Python/uv maintainer toolchain: the compute tool and its test suite follow the `kit_release_gate.py`/`agent_pin_gate.py` pattern.
- ADR-0007 / ADR-0013 / ADR-0014 — docs site: the measurement page joins the committed nav, and the staging wrapper derives its config from it, so no staging change is needed.
- ADR-0009 / ADR-0010 — kit release discipline: not triggered; the change touches no kit-owned path (`KIT-MANIFEST.yaml` untouched, no version bump, no release).
- ADR-0011 — unified checkout pin: the compute workflow adopts `actions/checkout@v7`; the Start setter checks out nothing and sits outside the invariant.
- ADR-0017 — project name in prose: the measurement document renders the project name in prose with slugs for identifiers.
- ADR-0019 — project-writing credential: this change is the recorded second consumer of `PROJECTS_PAT`, consumed in the same App-migratable shape; no new credential decision is made here.

## New Durable ADRs Created

- None - no major durable architectural decisions were introduced. The credential commitment is ADR-0019's, which already names this change; the routing, toolchain, and checkout-pin commitments are ADR-0005/0008, ADR-0006, and ADR-0011 honored as-is. The measurement semantics — unassisted-baseline yardstick, the three metrics, working-day math — are capability-level behavior carried by the `enhancement-factor-measurement` spec and the measurement document, not architecture decisions, and the estimate-carrier choice is a capability contract that #92's adopter transfer may extend within the same spec.
