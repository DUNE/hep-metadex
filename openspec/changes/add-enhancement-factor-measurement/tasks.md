> Verification approach for this change (tasks-stage resolution, mirroring the #34, #35, and
> #80 precedents and issue #20's suite deferral): no runtime application exists for an
> acceptance runner to boot, so acceptance-suite scaffolding stays deferred until the first
> runtime change. Scenario verification here is the validation gate (`valid: true` per
> ADR-0003), the tool's unit-test suite — the real behavioral tests for the estimate parse,
> working-day math, banding, capping, and branch classification — scratch-state checks of
> the advisory paths, the strict docs build, and the live dogfood on the next change cut
> after landing: the measurement writes need board fields and a credential only the
> maintainer can provision, so the live checks follow those manual steps, and this change's
> own issue #91 predates the rubric and advisory-skips by design.

## 1. Compute tool — pure functions, test-first (tools/enhancement_factors.py)

- [x] 1.1 Scaffold `tools/enhancement_factors.py` (three modes: `start`, `compute`, `sweep`; pure compute core over a thin GraphQL I/O layer, design D3) and `tools/enhancement_factors_test.py`; write failing unit tests for the estimate parse (design D2, D5): the pinned `**Estimate:** N days unassisted` label, first match in the body, decimal in 0.25 steps, 0.25–100 sanity bounds, and an absent label yielding the skip sentinel
- [x] 1.2 Red → green: working-day math (design D2) — UTC date reduction, half-open Monday–Friday counting (`[start, end)`), the 0.25 floor, the 16 cap, and factor banding with capped values landing in `8x+`; cover same-day, Friday→Monday, weekend-spanning, and multi-week spans
- [x] 1.3 Red → green: metric derivations (design D1) — impl factor, delivery factor, and review latency from boundaries; the earliest-merged `<issue>-apply-*` tiebreak with the closed-unmerged fallthrough; each metric resolving independently; the `not planned` exclusion
- [x] 1.4 Red → green: branch classification (design D4) — the issue-branch regex `^[0-9]+-(?!apply-)[a-z0-9][a-z0-9-]*$` accepting planning branches and rejecting apply branches and non-branch refs, plus head-commit timestamp → UTC date extraction

## 2. Compute tool — GraphQL I/O layer

- [x] 2.1 Implement the stdlib `urllib` client consuming `GH_TOKEN` (design D3): request construction and response parsing unit-tested via fakes, no shell interpolation anywhere — the issue body never leaves Python
- [x] 2.2 Field and option resolution by name against project #43's constants (design D6): a missing field or option draws an advisory naming exactly what to create and exits 0
- [x] 2.3 Item membership (design D6): resolve the issue's board item, add it if absent (additive-only), mirroring the Start setter's ensure-membership rule
- [x] 2.4 Writes (design D5, D6): Start only-if-empty; number fields rounded to two decimals; the date field; the Factor band option; and the Start backfill from the branch's earliest commit via the commits API (count, last page, earliest committer date)
- [x] 2.5 Advisory surface (design D8): every anticipated skip and failure path exits 0 with a `::warning` annotation — missing estimate, missing credential, missing fields, unresolvable boundaries, `not planned` closures

## 3. Workflows (.github/workflows/, repo-local — never kit)

- [x] 3.1 Create `enhancement-factors-start.yml` (design D4): `on: push` with `branches-ignore: [main]`, checkout at the unified pin `actions/checkout@v7` (ADR-0011), the DUNE-org action-policy header comment, minimal permissions, per-ref concurrency with `cancel-in-progress: true`, and the push's ref plus head-commit timestamp env-carried into the tool's `start` mode
- [x] 3.2 Create `enhancement-factors.yml` (design D5): `on: issues: [closed]` plus the weekly `schedule` cron, checkout at the unified pin, the DUNE-policy header, minimal permissions, and the close context env-carried into the tool's `compute` mode with the schedule running `sweep`
- [x] 3.3 Wire both workflows to consume `PROJECTS_PAT` as `GH_TOKEN` — never `GITHUB_TOKEN` — per ADR-0019 (design D7)
- [x] 3.4 Scratch-verify the wiring (design D8; discard scratch artifacts afterward): without the secret, runs advisory-skip green; with the secret but no board fields, the advisory names the missing field; a push to a non-matching ref no-ops green

## 4. Documentation and glossary

- [x] 4.1 Write `docs/measurement.md` ("Enhancement Measurement") per the spec's measurement-document requirement: purpose; lifecycle placement; the unassisted-baseline estimation rubric with its five phases, quarter-day steps, session-counting and reference-class crutches, and 0.25-day floor; each metric's derivation — formulas, the working-day convention, floor, cap, exclusions; interpretation guidance — per-iteration medians read over Closed-field buckets, bands over raw numbers; every measurement term defined; where to view the data; and the operational checklists — the filer's estimate format, the maintainer's six-field provisioning with Public visibility (no Target date), Insights configuration, the shared credential, and the compute workflows — with the missing-step behavior: advisory failure, no values written
- [x] 4.2 Add the nav entry to `zensical.toml`'s Maintainers section: "Enhancement Measurement" = `measurement.md` (design D9)
- [x] 4.3 Add the five glossary entries to `glossary/domain.md` — unassisted baseline estimate, impl factor, delivery factor, review latency, factor band — with definition, use-when, and avoid guidance
- [x] 4.4 `docs/maintainer.md`: add the divergence-manifest row for the two workflows plus the tool (the agent-pin-gate row shape, citing ADR-0005/ADR-0008, ADR-0019, and #91), and name the measurement workflows as the credential's second consumer in the Project-Writing Credential section
- [x] 4.5 Verify the docs: `uv run tools/docs_site.py build` passes the strict gate; the measurement page renders in the Maintainers section; the new glossary entries stage as reference content

## 5. Board configuration (maintainer-side, manual — per the 4.1 checklist)

- [ ] 5.1 Maintainer provisions the six fields on project #43: Start date (Date), Estimate days, Impl factor, Delivery factor, Review latency (numbers), Factor band (single select with `<1x`, `1-2x`, `2-4x`, `4-8x`, `8x+`) — every field Public visibility, and no Target date field
- [ ] 5.2 Maintainer configures Insights: average Impl factor grouped by the existing Closed field, plus a count of issues per Factor band

## 6. Completion and acceptance

- [x] 6.1 Run the tool's unit-test suite green through the maintainer toolchain: every pure function and request shape covered, zero failing tests
- [x] 6.2 Run `openspec validate add-enhancement-factor-measurement --type change` and confirm `valid: true` (ADR-0003; the schema's `--strict` guidance is superseded by ADR-0003)
- [x] 6.3 Sweep the delta-spec scenarios against the implemented state: every requirement of `enhancement-factor-measurement` maps to tool behavior, workflow wiring, or a documented guard; the `docs-site` navigation delta holds in the built site; the advisory-only posture holds on every path
- [x] 6.4 Commit implementation work per BDD zone rules and conventional commits (`(#91)` subject suffix); cut the apply branch `91-apply-add-enhancement-factor-measurement` from `main` after the planning merge, push, and open the implementation pull request per the git discipline — open-and-gate: present it at the **Human review gate**; the merge happens only on the maintainer's merge-time approval
- [ ] 6.5 Confirm the live dogfood on the next change cut after landing: it records an estimate at filing, its first issue-branch push sets Start, and its close writes every metric field — with #91 itself advisory-skipping (no estimate label) exactly as designed
- [ ] 6.6 Archive-time: from `main` with the implementation merged back and a clean working tree, the archive commit carries `Closes #91`
