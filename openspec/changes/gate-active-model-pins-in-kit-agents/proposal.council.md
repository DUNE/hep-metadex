# Council Notes: proposal.md

## Author Summary

One author round (`adversarial-author`). The draft carried the four template sections, named the single-capability contract (`agent-pin-gate` new; no modified capabilities), covered all three deliverables and four rules, stated the no-breaking-changes and no-kit-release expectations, and left the three issue-delegated decisions open with two narrowing constraints. Author's deliberate choices: bolded **Model pin** only for the adopter-owned project-local reference and kept the gated frontmatter pin unbolded; called "Kit ships unpinned agent roles" a requirement (the spec's own wording) rather than the issue's "spec scenario"; listed the glossary term and divergence-manifest rows as standing-convention deliverables.

## Reviewer Challenges

- The narrowing claim "a repo-local script cannot run in validate.yml" overstated a tradeoff as an impossibility — a guarded, host-conditional step would not break adopters — and thereby pre-decided the open carrier decision.
- "Whether the **Kit release gate** also refuses to publish a bundle" conflated the archive-time containment gate with `release.yml`'s pre-publish gates; the Kit release gate does not publish.
- "release.yml cuts from `main`, which the gate already protects" rested on an unverified premise: a push-triggered check runs after the fact, and only a PR check blocks, subject to branch-protection settings not visible in the tree.
- Impact was ambiguous on what the wired CI step runs (check only, or check plus unit tests), leaving the python3-versus-uv toolchain question open in the wrong artifact.
- Unverified implementation specifics (exact `unittest discover` invocation, "Python 3.14") belong in design/tasks, not the why-doc.
- The capability's gate-check bullet did not bound "active pin" (empty value, `model:` outside frontmatter), which would bite when writing scenarios.
- Minor: the flat "docs/harnesses/opencode.md untouched" claim ignored that the kit-owned-carrier branch could make the shipped-scaffolding docs stale.

## Resolutions

- Accepted: the carrier constraint restated as a tradeoff — a kit-shipped carrier needs a guarded, host-conditional step and changes kit paths, so a **Kit release** follows; the decision stays open.
- Accepted: the third open decision now names both anchors precisely — `release.yml`'s pre-publish gates or the archive-time **Kit release gate**.
- Accepted (softened): the `main`-protection claim now says the pull-request leg reviews before merge, claiming nothing about branch protection.
- Accepted: Impact states the CI step runs the check itself (stdlib-only, preinstalled `python3` suffices); the unit-test suite is a deliverable of the tool within the **Maintainer toolchain**, and anything more about CI scope is design's to settle.
- Accepted: implementation specifics trimmed; the tools bullet cites the ADR-0006 toolchain discipline without the invocation.
- Accepted: the "active pin" definition added as one clause — an uncommented `model:` key with a value inside the file's YAML frontmatter — in both What Changes and the capability bullet.
- Accepted: the kit-shipped paragraph now flags the scaffolding-docs review the kit-owned-carrier branch would require.
- Rejected: none.

## Remaining Risks

- The push-to-`main` leg of the check catches rather than blocks; the pull-request leg is the blocking surface, and its force depends on the repository's required-check policy, which lives in GitHub settings rather than the tree.
- The "active pin" clause bounds the concept, but the exact frontmatter parsing rules (empty values, unterminated frontmatter, indented `model:` keys) are unverified against OpenCode's frontmatter grammar and must be pinned down in design and the spec scenarios.
- If design later chose the kit-owned `validate.yml` as carrier, the change would unexpectedly require a **Kit release** and a shipped-scaffolding docs review — the leading direction (a repo-local carrier workflow) avoids both, but the decision is deliberately still open.
