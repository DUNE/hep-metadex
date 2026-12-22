# Council Notes: proposal.md

## Author Summary

- Draft authored by the `adversarial-author` subagent from issue #80's intent material plus the eight settled maintainer decisions (PAT credential, `opened` + `edited` triggers, all-project propagation, advisory-only failure, GraphQL surface, new `pr-project-inheritance` capability, repo-local kit layering, resolved evidence limitation).
- The draft traced all six issue rules and all four deliverables, committed to the concrete workflow filename, and left secret naming and call shapes to design.
- Process note: a routing slip sent the review prompt to the author's session first; the author produced a self-critique list (non-canonical), then a fresh `adversarial-reviewer` session produced the canonical challenge list. Both were reconciled; the independent list is the review of record.

## Reviewer Challenges

- Untrusted-input hygiene was dropped from the Kit reminder pattern enumeration despite being an explicit issue deliverable — the PR title is attacker-controlled text processed under a broad-scope PAT (both reviewers).
- The skip contract covered only "no reference," not unresolvable references (nonexistent issue, cross-repository number, inaccessible project), and never committed to per-project vs whole-run failure isolation (both reviewers).
- A missing or invalid credential must be a graceful-skip condition: an unset `GH_TOKEN` fails the `gh` step, and a failed step is a failed check run — the exact case unconfigured clones hit on every PR (reviewer).
- "The workflow can never fail the check run" is an overclaim — YAML/runner faults can fail any check; the new check must not be made required in branch protection (both reviewers).
- The Modified-Capabilities rationale ("the invariant does not reach it") seeds a dangerous exemption reading; the correct frame is vacuous satisfaction within scope (reviewer).
- "Zero runtime footprint for adopters" overclaims: clones inherit the workflow file automatically (reviewer).
- Fork-opened PRs never receive repository secrets, so the population the board flip served (HSF contributors) is unserved; `pull_request` vs `pull_request_target` is an unrecorded design question (author).
- The idempotency mechanism as stated hides a check-then-act race: concurrent `opened`/`edited` runs can both add; no API-level dedupe exists (reviewer).
- Add-only semantics were undeclared: manual removals get re-added on later edits, and a title reference switch leaves the PR on both boards (both reviewers).
- PAT costs understated: writes attributed to a personal account, silent expiry degradation, and the App upgrade path requires a token-minting action that breaks the zero-actions property (both reviewers).
- HOW bleed: GraphQL named in Why; the membership-diff mechanism in What Changes; duplicated facts across sections (both reviewers).
- The `edited` rationale ("late-added reference") contradicts the verified from-birth convention; its real value is malformed or revised references, and it fires on any PR edit (both reviewers).
- Rule (f)'s kit-layer record had no stated owner, risking the specs phase dropping a rule it can see (author).
- Point-in-time verifications (2026-12-18) should not read as ongoing guarantees (reviewer).
- Verify "Kit reminder" is a registered glossary term (reviewer) — verified present in `glossary/technical.md`; no action.

## Resolutions

- Accepted: all challenges above, folded into the final text — hygiene restored to the pattern and the capability contract; skip taxonomy extended with per-project isolation and missing-credential graceful-skip; "no association outcome fails the status" plus the branch-protection note; vacuous-satisfaction rationale; clone/fork honesty including the `pull_request_target` design question; sequential-only duplicate promise with the concurrency-group mitigation named; event-time, additive-only semantics declared; PAT tradeoffs recorded without relitigating the settled route; WHY/HOW trim with GraphQL confined to Impact; `edited` reworded; rule (f) explicitly routed to tasks and acceptance; verifications dated.
- Rejected: none — no challenge conflicted with the settled decisions, template, or project rules.
- Deferred to design.md: exact GraphQL call shapes; the secret's name; concurrency-group mechanics; the `pull_request` vs `pull_request_target` decision; the credential-setup documentation's home; a proactive PAT-expiry reminder; multi-reference title disambiguation policy.

## Remaining Risks

- Fork-opened PRs remain unserved until design resolves the trigger-source question (or explicitly accepts the gap).
- The personal-PAT lifecycle degrades silently to advisory skips and couples the automation to one account — accepted with the settled route; issue #91's App migration is the exit.
- The Modified-Capabilities = None reasoning is current-scope: a future broadening of workflow-action-pinning (for example, to credential handling) re-opens it.
