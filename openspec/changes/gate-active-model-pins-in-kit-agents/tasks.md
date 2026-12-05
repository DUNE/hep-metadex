> Verification approach for this change (issue #68 deliverables and out-of-scope;
> ADR-0016; design D1–D7, Risks): acceptance-suite scaffolding stays deferred —
> no `acceptance-tests/` exists to extend, the repository is zero-runtime, and
> the precedent from #47 and #60 allocates acceptance wiring to its own change.
> The delta scenarios verify at their observable boundaries: the gate's
> scenarios through the unit-test suite (the check is a deterministic CLI
> boundary), the wiring scenarios by dogfooding — the carrier workflow runs the
> gate on this change's own pull request — the release-side and docs scenarios
> by inspection, and spec validation on `valid: true` (non-strict per
> ADR-0003 — fenced Gherkin is the single scenario source). The tool lands
> test-first per the apply guidance. File edits go through the senior-dev
> subagent in small batches, per the project context; senior-qa is not engaged
> — there is no acceptance wiring in this change. `tasks.md` is zone-neutral;
> every group below is code zone (nothing under `openspec/` is edited at apply
> time beyond these checkboxes).

## 1. The check tool, test-first (code zone)

- [x] 1.1 Via the senior-dev subagent, red: write `tools/agent_pin_gate_test.py` failing-first — stdlib `unittest`, the module loaded by file path, scratch trees under the approved `/tmp/opencode` scratch area — covering the spec scenarios: an active pin fails with the file named and the invariant pointed at; commented placeholders and warning comments pass; a `model:` mention outside the frontmatter block passes; nested and empty-value `model:` keys pass; a clean agent directory passes; an unreadable manifest fails loudly; an agent directory not kit-owned per the manifest fails loudly; exit codes are 0 and 1; the manifest's agent-directory entry drives the scanned set (design D4–D6; spec: `agent-pin-gate`, "Validation-time active-pin gate")
- [x] 1.2 Green: implement `tools/agent_pin_gate.py` — stdlib-only, the `kit_release_gate.py` pattern (argparse, user-facing error class, loud failure on unreadable inputs, PASS/FAIL verdict, pasteable fix, exit 0/1); detection is `^model:\s*\S+` inside the file's leading `---`-delimited frontmatter block; kit ownership loads from the `KIT-MANIFEST.yaml` `paths:` block; run `uv run python -m unittest discover -s tools -p "*_test.py"` and confirm the whole tools suite is green, including the pre-existing `kit_release_gate` tests
- [x] 1.3 Confirm the gate passes on the current tree — a PASS verdict naming the scanned set; only commented placeholders exist (design D6; spec: `agent-pin-gate`, "Commented placeholders and warning comments pass")
- [ ] 1.4 Commit as `feat(tools): add the agent pin gate check (#68)` — `tools/` only

## 2. Carrier workflow (code zone)

- [x] 2.1 Via the senior-dev subagent: create `.github/workflows/agent-pin-gate.yml` — workflow name "Agent pin gate"; triggers `pull_request:`, `push: branches: [main]`, and `workflow_dispatch:`; `permissions: contents: read`; `actions/checkout@v7` (ADR-0011); one run step invoking `python3 tools/agent_pin_gate.py` — stdlib-only, so no toolchain setup and no Actions beyond the pinned checkout (design D2; spec: `agent-pin-gate`, "The gate runs on every pull request and push to main")
- [ ] 2.2 Commit as `ci(gate): run the agent pin gate on pull requests and pushes to main (#68)` — the workflow only

## 3. Release-side refusal (code zone)

- [x] 3.1 Via the senior-dev subagent: add a pre-publish gate step to `.github/workflows/release.yml`, conditioned on the version-bump path and placed before "Publish the kit release", running `python3 tools/agent_pin_gate.py` and refusing to publish on failure (design D3; spec: `agent-pin-gate`, "The release workflow refuses a bundle carrying an active pin")
- [ ] 3.2 Commit as `ci(release): refuse to publish a bundle carrying an active model pin (#68)`

## 4. Maintainer docs and glossary (code zone)

- [x] 4.1 Via the senior-dev subagent: record the gate in `docs/maintainer.md` — a Repository Configuration bullet beside the existing ADR-0015 invariant bullet stating what the gate checks, where it runs, and what its failure means; a divergence-manifest row for `.github/workflows/agent-pin-gate.yml` plus `tools/agent_pin_gate.py` as repo-local maintainer automation that never ships; and the `release.yml` row's description gains the pre-publish pin gate (design D7; spec: `agent-pin-gate`, "Gate documentation in the maintainer guide")
- [x] 4.2 Add the glossary term **Agent pin gate** to `glossary/technical.md` — the gate, its carrier workflow, and its release-side refusal, repo-local and never shipped (design D7; the glossary skill's standing convention)
- [ ] 4.3 Commit as `docs(maintainer): record the agent pin gate beside the invariant documentation (#68)`

## 5. Verification, PR, and archive

- [x] 5.1 Run `openspec validate gate-active-model-pins-in-kit-agents --type change` and confirm `valid: true` (non-strict per ADR-0003; the CLI's fenced-scenario step warnings are the known issue ADR-0003 records)
- [x] 5.2 Sweep the deliverables against issue #68's rules: the check fails on an active pin and passes with commented placeholders (unit suite green); the failure message names the offending file and points at `docs/harnesses/opencode.md` § "What the Kit Guarantees"; the carrier triggers on every pull request and push to `main`; the release-side step sits on the bump path before publishing; the maintainer-docs bullet and divergence rows are in place; no agent file edited; no adopter-side validation; no kit copy-list path touched
- [ ] 5.3 After the planning PR merges to `main`, cut the apply branch per the apply workflow, push, and open the implementation PR referencing issue #68; confirm the agent pin gate itself runs green on the PR (dogfooding), alongside `openspec validate` and the kit reminder — no kit version bump and no changelog section: the change touches no kit copy-list path, so no kit release is required (ADR-0009, ADR-0010)
- [ ] 5.4 Present the implementation PR at the human review gate — link, checks status, change summary — and wait for explicit merge-time approval; merge only on that approval (openspec-git-discipline; a task-list step is not the approval and the gate exempts no change type)
- [ ] 5.5 After merge: run the kit release gate (`uv run tools/kit_release_gate.py 68`) and confirm it passes reporting no kit paths touched; archive then proceeds via the archive workflow with OpenSpec Sync and the repository's standing archive guidance
