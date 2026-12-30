## Context

Pull requests here are cut from an **issue branch** and titled with the issue's `(#N)` suffix from birth; `Closes #N` lands only in the archive-phase commit, so no development link exists at PR-open time for native features to key on. The Projects field on PRs is therefore curated by hand or left empty. The API path is verified live (2026-12-18): GraphQL `issue.projectItems` enumerates an issue's projects with the current credential, and `addProjectV2ItemById` links a PR to a project. `GITHUB_TOKEN` is repository-scoped and cannot access Projects, so a repository-secret credential is required; the settled route is a classic PAT (org-owner approval for a GitHub App is uncertain). The **Kit reminder** workflow is the standing precedent for repo-local advisory automation: DUNE-policy header, minimal permissions, `::warning` annotations, never a failing status, env-carried untrusted values. In-force ADRs that constrain this design: ADR-0005 (host-conditional automation), ADR-0008 (`.github/` routing for repo-local automation; no kit redistribution here), ADR-0011 (checkout pin — satisfied vacuously, zero actions), ADR-0009/0010 (kit release discipline — not triggered, no kit-owned paths change).

Container view — the workflow inside the repository, one secret, one API, no board identity in code:

```mermaid
flowchart LR
    PR["pull request event<br/>(opened / edited payload)"]
    subgraph REPO["hep-metadex repository"]
        WF["pr-project-inheritance.yml<br/>(repo-local advisory workflow, zero actions)"]
        SEC["PROJECTS_PAT secret<br/>(classic PAT: repo + project scopes)"]
    end
    API["GitHub GraphQL API"]
    BOARD["GitHub Projects boards<br/>(resolved at runtime)"]
    PR -->|"title + node id arrive in the payload — no checkout"| WF
    SEC -.->|"consumed as GH_TOKEN by preinstalled gh"| WF
    WF -->|"read: issue projectItems,<br/>PR projectItems"| API
    WF -->|"write: addProjectV2ItemById,<br/>missing projects only"| API
    API --- BOARD
```

- Boundaries: everything is repo-local maintainer automation; nothing ships in the **Workflow scaffolding**, and no adopter receives the workflow by kit install (a full clone inherits the file, which runs and advisory-skips without the secret).
- Responsibilities: the event payload supplies the title and node ID; the secret supplies identity; the GraphQL API supplies membership truth; the workflow only parses, diffs, and adds.
- Key relationship: no board is named anywhere — membership is resolved at runtime from the referenced issue, so the workflow follows issues onto any board.
- Assumptions: the terminal `(#N)` suffix reliably references the change's issue; the PAT retains board write access; fork PRs are rare to nonexistent in this repository's workflow.

## Goals / Non-Goals

**Goals:**

- A pull request lands on every GitHub Project its title-referenced issue belongs to, at event time, without manual curation.
- Advisory-only posture: no skip, failure, or missing credential can fail the check run.
- Zero actions in the workflow, so the DUNE Actions policy is satisfied with nothing to vet.
- Documented credential lifecycle for maintainers, including the GitHub App upgrade path issue #91 can later take.

**Non-Goals:**

- Serving fork-opened pull requests (secret is withheld from fork-triggered runs; see Decisions).
- Retroactive propagation when an issue joins a project after the PR's last event; removal of PRs from boards; board-side configuration of any kind.
- Kit redistribution to adopters; any kit release (no kit-owned path changes).
- PAT-expiry monitoring automation (noted under Open Questions).

## Decisions

**1. Trigger source: `pull_request` (`opened` + `edited`), not `pull_request_target`.**
Fork-triggered `pull_request` runs do not receive repository secrets, so a fork PR advisory-skips on the missing credential. Serving forks would require `pull_request_target` — defensible here (the workflow definition comes from the base branch, checks out nothing, and processes only env-carried payload values), but it creates a standing run-with-secret surface for fork-authored payloads, and this repository's PRs are maintainer-cut issue branches. Alternative rejected for v1; the flip is documented in the maintainer docs as the remedy if HSF contributors begin opening fork PRs needing board visibility.

**2. Credential: classic PAT, secret name `PROJECTS_PAT`.**
Created with `repo` + `project` scopes, stored once, consumed as `GH_TOKEN` by preinstalled `gh`. Setup, rotation, and the App upgrade path are documented in `docs/maintainer.md` alongside the divergence-manifest row. The upgrade path is honest about its cost: a GitHub App needs `actions/create-github-app-token` (GitHub-created, policy-compliant) plus App ID and private-key secrets — a token-minting step that ends the zero-actions property.

**3. API surface: raw GraphQL via `gh api graphql`.**
One query fetches both the referenced issue's `projectItems` (with project IDs) and the PR's current `projectItems`; the script diffs them; `addProjectV2ItemById` runs once per missing project ID. Alternatives considered: `gh project item-add` (needs per-project owner and number resolution — extra lookups and an org/user disambiguation) and the 2025 REST items API (unproven here; GraphQL is the path verified live) — both rejected.

**4. Race mitigation: per-PR concurrency group, `cancel-in-progress: true`.**
The kit-reminder precedent. A new `opened`/`edited` event supersedes the run in flight, collapsing the check-then-act race window to near zero; the residual same-instant race is accepted as best-effort (no API-level dedupe exists).

**5. Title parsing: terminal-suffix regex `\(#([0-9]+)\)[[:space:]]*$`.**
The repo's convention is a subject *suffix*; only the terminal `(#N)` is honored. Non-terminal occurrences — including a second issue number in a cherry-pick-style title — are ignored; a title with no valid terminal suffix is a skip. Simplest semantics that are true to the convention.

**6. Advisory surface: run-log `::warning` annotations only.**
Unlike the **Kit reminder**, whose PR comment is actionable merge advice, these skips are informational; annotations surface in the checks UI without timeline noise. The unresolvable-reference annotation names the parsed number so the author can fix the title.

**7. Untrusted-input handling: the title and every derived value travel by environment variable.**
`PR_TITLE` enters the run block via the step's `env:` map — never inline `${{ }}` — and all parsing, lookups, and mutations operate on env-carried values. This is the single security-relevant discipline in the workflow; the spec carries it as a requirement.

**8. Failure posture: every anticipated path exits green.**
Skip, unresolvable, inaccessible, and missing-credential paths all `exit 0` with at most an annotation; no step uses `continue-on-error` to mask an unhandled failure, and the check is documented as never to be made required in branch protection.

Dynamic view — one run of the workflow, every path exiting green:

```mermaid
sequenceDiagram
    participant EV as pull_request event
    participant WF as workflow run
    participant API as GraphQL API
    participant CK as PR check run
    EV->>WF: opened / edited (title, node id)
    WF->>WF: guard: PROJECTS_PAT present and non-empty?
    alt secret missing or invalid
        WF->>CK: advisory annotation (green exit)
    else
        WF->>WF: parse terminal (no. N) from env-carried title
        alt no valid terminal suffix
            WF->>CK: no additions (green exit)
        else
            WF->>API: issue(no. N) projectItems + PR projectItems
            alt reference unresolvable
                WF->>CK: advisory naming the number (green exit)
            else
                loop each project of the issue
                    alt PR already a member
                        WF->>WF: no change
                    else if project inaccessible to the credential
                        WF->>CK: per-project advisory (loop continues)
                    else
                        WF->>API: addProjectV2ItemById
                        Note over WF,API: the pull request becomes a project member
                    end
                end
                WF->>CK: exit green
            end
        end
    end
```

## Risks / Trade-offs

- [PAT expires or is revoked; the automation silently degrades to advisory skips] -> every PR surfaces the annotation, making the degrade visible; rotation steps live in the maintainer docs; #91's App migration is the structural fix.
- [Board writes are attributed to the PAT owner's personal account] -> accepted with the settled route; recorded in the maintainer docs so the board's audit trail is not puzzling.
- [Fork-opened PRs never inherit] -> accepted v1 gap, visible as a missing-credential advisory on fork runs; the `pull_request_target` flip is the documented remedy.
- [A maintainer adds the check to branch protection's required set] -> maintainer docs state it must never be required; the spec's advisory-only requirement governs.
- [Residual concurrent-event race duplicates an item] -> concurrency group with cancel-in-progress; collision probability negligible at this repository's event rate.
- [`edited` fires on every PR edit, re-running the lookup] -> re-runs are idempotent no-ops; rate-limit posture under one shared personal PAT is acceptable at this scale and revisited if it bites.

## Migration Plan

1. Land the workflow file — it is inert by construction: without `PROJECTS_PAT` every run advisory-skips green.
2. Maintainer creates the classic PAT (`repo` + `project`), stores it as the `PROJECTS_PAT` repository secret.
3. Verify: open a test pull request from an **issue branch** whose issue sits on a board; observe the PR's membership appear and the check stay green; re-edit the title to observe the no-op re-run.
4. The divergence-manifest row and the credential documentation land in `docs/maintainer.md` in the same change.

Rollback: delete the workflow file and the secret. The automation is additive-only, so no board state needs cleanup beyond what board owners choose to remove by hand.

## Open Questions

- Whether issue #91's shared-credential work should trigger the GitHub App migration when it starts — its soft ordering records this change first, and the App route still needs org-owner involvement that is currently uncertain.
- A proactive PAT-expiry reminder (a scheduled workflow validating the token and annotating on approaching expiry) is a candidate for future repo-local automation; not in this change.
- No in-force ADR needs supersession: ADR-0005, ADR-0008, and ADR-0011 are honored as-is; no design choice here conflicts with the in-force set.
