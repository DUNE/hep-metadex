# ADR-0018: Treat the in-site root set as a parameter of the two-tier link rewrite

## Status

Accepted

## Date

2026-12-07

## Context and Problem Statement

ADR-0014 recorded the **two-tier link rewrite** with its staged set enumerated as the four reference roots — `glossary/`, `adr/`, `openspec/specs/`, `openspec/changes/archive/` — because that was the corpus its change staged. The landing page's "Contributing a change" bullet still bounces readers to the GitHub file browser (#83): the contribution policy, CONTRIBUTING.md, must stay at the repository root (GitHub surfaces it on pull-request and issue-creation pages) and cannot move into `docs/`, so pulling it in-site means staging a build-time copy — the reference-roots pattern applied to a single file. Two questions follow for every future root artifact (README, LICENSE, and CHANGELOG are each named as their own future decisions in #83's scoping): is adding a staged root an ADR-revising event, and can a staged root be a file rather than a directory tree? ADR-0014's decision substance — the two-tier rule, staging-owned target mapping, never-edited sources, the strict gate as tripwire, kit paths never newly staged — answers neither; its design notes built staged-page link resolution as forward-looking robustness, which CONTRIBUTING.md's root-relative links now exercise for real.

## Considered Options

- Treat the staged-root set as a parameter of ADR-0014's decision: the roots live in a table the staging pass owns, a root may be a directory tree or a single file, and adding one is an ordinary change (spec delta plus implementation) carrying its own issue-scoped decision
- Record a successor ADR per newly staged root (rejected: each new root would re-state the unchanged two-tier rule and its boundaries; the decision history would grow entries that carry no new decision)
- Fix the set at the four reference roots and treat CONTRIBUTING.md as an exception (rejected: the enumeration was the corpus at ADR-0014's time, not the decision's substance; a frozen list converts every future reader-experience fix into an ADR revision)

## Decision Outcome

Chosen option: "the staged-root set is a parameter of the **two-tier link rewrite**", because the rule ADR-0014 recorded is about how links resolve — in-site-root targets become staged site pages, remaining root artifacts become absolute GitHub URLs — not about which roots exist. The set lives in the staging pass's table (directory entries prefix-match, single-file entries exact-match), and each addition is an ordinary change that must carry its own spec delta and its own justification, with the two-tier rule and every ADR-0014 boundary holding unchanged. CONTRIBUTING.md joins as the first single-file **in-site root**, staged at its mirrored `reference/` path with the source never edited, and the resolver's staged-page half — the forward-looking robustness ADR-0014's design noted — generalizes to root-relative links as its first real corpus. This extends ADR-0014 without superseding it, following the revision-not-supersession pattern the **documentation site** ADR line set (ADR-0007 with ADR-0002, ADR-0013 with ADR-0007, ADR-0014 with ADR-0007).

### Consequences

- Good, because future root-artifact staging decisions (README, LICENSE, CHANGELOG) have a first-class anchor: they are ordinary changes against the parameter, not ADR revisions, and each still carries its own issue-scoped decision on its own merits.
- Good, because the two-tier rule's machinery — mirrored `reference/` paths, staged-geometry pass-through, GitHub-tier fallback — covers single-file roots with no new rule, which CONTRIBUTING.md's 18-link corpus exercises end to end.
- Bad, because the staging pass's table is now load-bearing configuration: a wrong entry stages the wrong path set, and the strict gate plus the unit tests are the tripwires.
- Follow-up: the `glossary/technical.md` **in-site root** row lands with #83's implementation; each future root addition records its own rationale in its own change.
