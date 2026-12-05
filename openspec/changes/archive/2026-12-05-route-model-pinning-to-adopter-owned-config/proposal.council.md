# Council Notes: proposal.md

## Author Summary

One author round (`adversarial-author`). The draft carried the exact template sections, named the three-capability contract (`harness-model-config` new; `kit-releases`, `docs-site` modified), covered all seven deliverables, six rules, four interview resolutions, and the kit-release requirement. Author's deliberate choices: carried the OpenCode 2.4.4 probe findings as asserted fact from issue #60 without re-verification; treated `opencode.jsonc` as covered everywhere `opencode.json` is; left exact requirement placement open between capabilities; folded interview resolutions in without attribution; used "roles ship, models stay home" as the framing phrase.

## Reviewer Challenges

- The `kit-releases` bullet named only `opencode.json`, making the capabilities contract internally inconsistent on `opencode.jsonc`.
- The out-of-scope clause "no provider definitions or credentials committed anywhere" textually collides with resolution 4's annotated global-config snippet in the doc.
- "Keeps provider keys out of the repository by construction" overclaims what gitignore and `{env:VAR}` examples guarantee.
- The glossary commitment in Impact was neither a stated deliverable nor listed with an ownership class.
- The never-touch + gitignore rule was stated in full in both `harness-model-config` and `kit-releases`, inviting divergent double-written delta specs.
- Suggestions: record version provenance for the probe findings; add the already-committed migration edge; break the new capability's run-on description into requirement-sized statements; verify repo-state assertions (manifest classes, which agent files carry `# model:` lines, whether `docs/` ships wholesale); reword "carries a real working global config"; pin gitignore patterns to anchored forms.
- Risks: the frontmatter-precedence invariant rests on a single verified version; the scrub scope of the maintainer's snippet (credentials only, or identifiers too) was unspecified; possible asymmetric guidance if other agent files carried uncommented model lines.

## Resolutions

- Accepted: both personal-config filenames now named in the `kit-releases` delta and the manifest bullet; the out-of-scope clause now bars *usable* provider definitions and real credentials, with the doc illustration explicitly credential-free and genericized; the security claim scoped to what the mechanisms guarantee; the glossary commitment retained under the glossary skill's standing authoring convention and listed as repo-local reference content; requirement ownership assigned — behavioral rule in `harness-model-config`, manifest classification as its enforcement in `kit-releases`; the capability description broken into four requirement-sized statements; the snippet reworded to "annotated, scrubbed illustration derived from the maintainer's global config"; anchored gitignore patterns stated.
- Accepted (verified against the tree, resolving the reviewer's verification asks): `openspec/config.yaml` is the sole never-touch entry today; `opencode.json.example` and `docs/` carry no manifest entry (only `docs/intent-prompt-guidelines.md` ships), so the new entries are additive and non-redundant; only `adversarial-author.md` and `adversarial-reviewer.md` carry `# model:` placeholders, so the two-file comment strengthening creates no asymmetry; `.gitignore`, `zensical.toml`, `docs/index.md`, `docs/setup.md`, and `docs/maintainer.md` are repo-local, so the Impact list was split into kit-shipped versus repo-local groups (the author draft had mislabeled the repo-local group as kit-owned).
- Accepted post-review (maintainer decision): the documentation's worked example links NRP's published client-configurations page with attribution instead of embedding a scrubbed derivative of the maintainer's global config — the published example carries no credentials (its token handling is `NRP_API_KEY` by environment reference), so linking commits nothing and eliminates the scrub-scope question entirely. Design D5 and the corresponding spec requirement were updated before commit.
- Deferred: manifest expression of the two filenames (pattern vs. two explicit entries) — design phase (resolved there as four explicit entries, D3); exact comment wording for the template and agent files — design/tasks.

## Remaining Risks

- The frontmatter-override invariant is verified against OpenCode 2.4.4 only; it is version-dependent behavior, and the harness doc must record the verified version rather than state it as timeless.
- The worked example's external link is not fetch-checked by the site build; a moved NRP page degrades silently, mitigated by attribution naming the source (design Risks).
- Gitignore protects against accidental commits only; already-committed personal config requires manual removal, and `git add -f` bypasses it.
