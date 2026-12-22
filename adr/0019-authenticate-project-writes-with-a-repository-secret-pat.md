# ADR-0019: Authenticate GitHub Project writes with a repository-secret PAT, consumed App-migratably

## Status

Accepted

## Date

2026-12-22

## Context and Problem Statement

Repo-local advisory automation is expanding beyond repository-scoped surfaces: #80 adds pull requests to org-owned GitHub Projects, and #91 (enhancement-factor measurement) is recorded to write project fields through the same kind of credential. `GITHUB_TOKEN` is repository-scoped and cannot access Projects at all, so any project-writing workflow needs a real credential. GitHub's recommendation for organization projects is a GitHub App, but creating and installing one on the DUNE organization — with org-level Projects permission — requires org-owner involvement the maintainer is not confident of obtaining. The choice is also shared infrastructure: whatever #80 provisions, #91 is recorded to share.

## Considered Options

- A classic personal PAT (`repo` + `project` scopes) stored as one repository secret, consumed directly as `GH_TOKEN` by the preinstalled `gh`
- An org-owned GitHub App with Projects read/write, minting per-run tokens via `actions/create-github-app-token`
- A fine-grained PAT — blocked from consideration: access to org-owned projects requires the organization to permit fine-grained PATs, an org policy that is not confirmed

## Decision Outcome

Chosen option: "a classic personal PAT stored as one repository secret, consumed directly as `GH_TOKEN`", because it is self-serve today with no org-owner involvement, and because the consumption shape — a single secret presented as `GH_TOKEN` to preinstalled tooling — is deliberately identical to what an App token would produce, so migrating later is a secret swap plus one token-minting step, not a workflow rewrite. The zero-actions property this enables (no checkout, no token-exchange action) also makes the DUNE organization's Actions policy trivially satisfied.

### Consequences

- Good, because project-writing automation can land now, independent of org-owner availability.
- Good, because every project-writing workflow (#80, then #91) consumes one credential the same way, keeping the eventual migration single-point.
- Bad, because board writes are attributed to the PAT owner's personal account, and expiry or revocation silently degrades the automation to advisory skips until the token is rotated.
- Bad, because fork-triggered workflow runs never receive repository secrets, so fork pull requests cannot be served by this credential shape.
- Follow-up: when org-owner approval for a GitHub App materializes, migrate by adding a token-minting step (`actions/create-github-app-token` — GitHub-created, policy-compliant) plus App ID and private-key secrets; this ends the zero-actions property and is recorded as an accepted trade in the maintainer documentation. Issue #91's shared-credential work is the natural trigger.
