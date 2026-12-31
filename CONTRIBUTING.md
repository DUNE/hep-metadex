# Contributing

Thanks for contributing. This policy is deliberately
[org-agnostic](glossary/domain.md): it names no organization-specific
process, so contributors from any experiment or institution work the same
way, and a hosting move changes nothing here.

## Every Change Starts as an Issue

Open a GitHub issue describing the problem or capability before proposing a
change. **One issue per change**, and the issue tracks the change's entire
lifecycle — proposal, implementation, verification, archive — so it stays
open until the change archives. The issue tracker is publicly viewable,
open and closed tickets alike.

New issues open through the [change form](.github/ISSUE_TEMPLATE/change.yml),
which pre-fills the [intent material](glossary/domain.md) template with
blank issues disabled. The template and its optional labeled sections are
defined in [Writing Issues](docs/intent-prompt-guidelines.md#writing-issues).

## Pull Requests

All work lands through pull requests:

- Branch from `main` as `<issue-number>-<change-slug>` — cut before the
  change's first commit — open the PR against `main`, and keep the
  [change lifecycle](docs/usage.md#the-change-lifecycle) — planning artifacts
  merge before implementation starts; implementation merges before anything
  archives (implementation branches follow the documented
  `<issue>-apply-<change>` pattern in [docs/usage.md](docs/usage.md)).
- Spec-validation CI must pass: `openspec validate` over all specs and
  changes, gating on `valid: true` ([ADR-0003](adr/0003-fenced-gherkin-single-source-validation-gate.md)).
- Proposing an improvement to a [common capability](glossary/domain.md) spec?
  That is [write-back](docs/usage.md#write-back-improving-a-common-capability):
  create the change with `--store hep-metadex` so it lands in this
  repository, from any directory.

## Conventional Commits

Commits use the conventional format, and **every commit references its
change's issue number as a `(#N)` subject suffix**:

```text
feat(catalog): add experiment reference resolution (#42)
docs(usage): describe store pull discipline (#42)
```

`Closes #N` appears **only in the archive-phase commit**, since one issue
tracks a change's entire lifecycle — closing it earlier would orphan the
later phases. Pull-request descriptions should not close the issue either;
the archive commit does.

## Glossary Discipline

Shared vocabulary is an artifact here, not an accident:

- When you introduce a term — in specs, docs, or code — add it to
  [glossary/domain.md](glossary/domain.md) (domain terms) or
  [glossary/technical.md](glossary/technical.md) (technical terms) with a
  definition, a *use when*, and an *avoid* column.
- Use existing terms per their *use when*/*avoid* guidance, and link a term
  on first use in a document.
- The [glossary skill](.agents/skills/glossary/SKILL.md) enforces this in
  agent-driven artifact workflows; human reviewers hold the same bar.

## Documentation Style

Pages under `docs/` follow the [docs style guide](docs/style-guide.md):
each rule is an observable prescription a reviewer can check. Read the
guide before writing or editing a docs page, and review docs changes
against it — the guide's own enumerated list is the rule set's source of
truth, and it governs kit-owned docs pages alongside the repo-local
ones.

## Where Decisions Live

Durable architectural decisions — topology, validation gates, licensing,
hosting — live as ADRs in [adr/](adr/), proposed through a change's `adr`
stage. If your change commits the project long-term, expect the review to
ask for one. See [docs/governance.md](docs/governance.md) for decision
rights and the review bar, and [docs/maintainer.md](docs/maintainer.md) for
how this repository relates to its upstream template.

Where each class of workflow convention lives — the schema for artifact
structure inside changes, `openspec/config.yaml` rules for per-stage
discipline, skills, commands, the authoring-guidelines doc, and `.github/`
for host-conditional automation — is decided by the kit-layering routing
rule in
[ADR-0008](adr/0008-route-workflow-conventions-to-kit-layers.md).

Content follows the same split as the channels that carry it. Behavior or
capability content shared across experiments rides the
[OpenSpec Store](glossary/technical.md) as a common capability spec,
proposed via write-back; workflow machinery rides the kit layers above and
reaches experiments through the [kit release](glossary/technical.md)
channel; material that belongs to this repository alone rides neither.
