## Context

The **Workflow scaffolding** ships agent files under the kit-owned `.opencode/agent/` manifest path. ADR-0015 and the `harness-model-config` requirement "Kit ships unpinned agent roles" hold that these files carry no active `model:` frontmatter pin: verified against OpenCode 2.4.4 (#60), a frontmatter pin overrides every adopter's project-local **Model pin** and cannot be overridden back without editing the kit-owned file. Enforcement today is conventional — the warning comments above the placeholder `# model:` lines in `adversarial-author.md` and `adversarial-reviewer.md` (the other two agent files carry no model line) and the spec scenarios. Nothing mechanical stops a future kit change from reintroducing a pin; it would ship silently in a **Kit release**.

All fifteen repository ADRs are in force (none supersedes another). The constraining set: ADR-0005 (`validate.yml` ships as host-conditional scaffolding — kit-owned), ADR-0006 (Python/uv repo-local **Maintainer toolchain**, never shipped), ADR-0008 (conventions route to kit layers), ADR-0009 (kit releases reconcile by `KIT-MANIFEST.yaml` classes; the `paths:` block is the copy list), ADR-0010 (the enforcement pattern: review-time advisory reminder plus archive-time release-containment gate, both repo-local), ADR-0011 (`actions/checkout` pinned at the newest major across workflows), ADR-0015 (the invariant itself, with the gate recorded as a follow-up candidate).

Stakeholders: kit maintainers and the CI pipeline acting for them (the gate's actor); **Workflow scaffolding** adopters (downstream beneficiaries); future kit changes that touch agent files (the gate's real target — they must fail loudly at review time, not ship).

```mermaid
flowchart TD
    ev["Pull request / push to main"] --> wf["Agent pin gate workflow<br/>.github/workflows/agent-pin-gate.yml (repo-local)"]
    wf --> chk["tools/agent_pin_gate.py<br/>stdlib-only, repo-local"]
    chk -->|"reads kit ownership from"| man["KIT-MANIFEST.yaml paths: block"]
    chk -->|"scans YAML frontmatter of"| ag[".opencode/agent/ agent files (kit-owned)"]
    chk -->|"PASS"| ok["Green check: no active pins"]
    chk -->|"FAIL: names the file, points at the invariant"| fail["Failing check at the validation boundary"]
    rel["release.yml (repo-local)"] -->|"pre-publish gate runs the same check"| chk
    rel -->|"publishes on a version bump"| kit["Kit release bundle"]
    kit -->|"installs / fast-forwards"| exp["Experiment repositories"]
    cfg["Adopter project-local opencode.json(c) — never-touch"] -.->|"per-actor Model pins apply because kit agents stay unpinned"| exp
```

- Boundaries: the gate is repo-local maintainer automation — the workflow and the script never ship in the **Workflow scaffolding**; the boundary they guard is this repository's `main` branch, the only source **Kit releases** cut from.
- The check reads ownership from the manifest's `paths:` block (the single copy-list source) and scans only the kit-owned agent directory's files, so a manifest change reaches the gate with no separate list edit.
- The release workflow reuses the same check as a pre-publish gate, closing the ship-silently path even if the validation boundary was bypassed.
- Adopter-owned configuration is never read: the gate inspects kit-owned files only.
- Assumption: OpenCode reads a top-level `model:` frontmatter key in agent markdown files (verified against 2.4.4); detection targets exactly that shape, nothing broader.

## Goals / Non-Goals

**Goals:**
- Mechanical, always-on enforcement of the unpinned-agents invariant at the repository's validation boundary: every pull request and push to `main` runs the check, and an active pin fails loudly — the file named, the documented invariant pointed at.
- The same refusal at the kit-release publishing boundary, so an active pin cannot ship in a **Kit release** even if validation was bypassed.
- Repo-local only: no kit copy-list path changes, no **Kit release** required, no effect on adopters.

**Non-Goals:**
- Changes to the agent files themselves — the comment warnings and placeholders stay exactly as shipped.
- Adopter-side or personal-configuration validation (gitignored, never-touch, outside the repository's reach); no general OpenCode-configuration linting.
- Harness documentation changes — the kit-owned `docs/harnesses/opencode.md` already documents the invariant; the maintainer-docs note is the only documentation deliverable.
- Running the gate in adopter repositories or shipping it in the kit.

## Decisions

### D1: A new tool, `tools/agent_pin_gate.py`, not an extension of the Kit release gate
The check is a standalone, stdlib-only script following the `tools/kit_release_gate.py` pattern: argparse CLI, a user-facing error class, loud failure on unreadable inputs, a PASS/FAIL verdict on stdout, exit 0/1, and a pasteable fix on failure. It reuses the pattern, not the code: the **Kit release gate** is an archive-time containment check over git history and published releases for one issue number; the pin gate is a working-tree scan with no issue argument and a different failure diagnosis. Alternatives rejected: a `--pins` mode on `kit_release_gate.py` — two unrelated contracts in one CLI (the issue-number argument is meaningless for a tree scan), and its per-cause fix output would have to serve both gates.

### D2: The carrier is a new repo-local workflow, not the kit-owned validate.yml
`.github/workflows/agent-pin-gate.yml` (workflow name "Agent pin gate") triggers on `pull_request:`, `push: branches: [main]`, and `workflow_dispatch:` — the same events `validate.yml` carries — with `permissions: contents: read`, `actions/checkout@v7` (ADR-0011's pin), and one run step invoking the check with the runner's preinstalled `python3` (the check is stdlib-only; no uv setup, no new Actions — the DUNE org policy admits only DUNE-owned, GitHub-created, or org-allowlisted actions). `validate.yml` is kit-owned and ships to adopters (ADR-0005); adopter repositories have no `tools/` directory and choose their own stacks, so a step running a repo-local script would fail there or ship as a permanently-skipped host-conditional guard — and either way change kit paths, requiring a **Kit release**. A repo-local workflow follows the `kit-reminder.yml`/`release.yml` precedent, keeps the whole change off the copy list, and satisfies "runs on every pull request and push to `main`" identically. Alternatives rejected: a step in `validate.yml` (breaks adopters or ships dead weight, plus a **Kit release**); a job inside `kit-reminder.yml` (that workflow is advisory by spec — it MUST NOT render a failing check status — and triggers only on `opened`/`synchronize`, not on pushes to `main`).

### D3: release.yml refuses to publish a bundle carrying an active pin
The release workflow gains one pre-publish gate step — conditioned on the version-bump path, before "Publish the kit release" — running the same check against the checkout being released. The harm scenario the issue names is a pin shipping silently in a **Kit release**; the publish step is the last mechanical boundary before adopters, the step reuses the existing tool unchanged, and releases already cut from `main`, which the pull-request leg reviews — this is defense-in-depth against a bypassed or skipped validation run, not a replacement for it. Alternatives rejected: no release-side check (relies entirely on the validation boundary, and the closure costs one workflow step); extending the archive-time **Kit release gate** (archive happens only after the pin already merged — too late to keep it out of a release cut, and D1 already rejects coupling the two contracts).

### D4: Detection reads the manifest for ownership and scans frontmatter for top-level pins
The check loads the `KIT-MANIFEST.yaml` `paths:` block with the same quoted-key extraction `kit_release_gate.py` uses (single-source copy list) and treats `.opencode/agent/` as the kit's agent directory, scanning every regular file under it. It fails loudly when the manifest is unreadable or the agent directory is not kit-owned per the manifest — an unclassified agent directory is itself a kit-discipline failure, and the gate must not silently decide nothing is kit-owned (the `kit_release_gate.py` precedent for unreadable inputs). An active pin is: a line in a file's leading YAML frontmatter block — from a `---` line at the top of the file through the next `---` fence — matching `^model:\s*\S+`: an uncommented, unindented `model:` key with a non-empty value, exactly the shape OpenCode reads and #60 verified as the overriding pin. Commented placeholder `# model:` lines, the `#`-prefixed warning comments, body or fenced-code mentions outside the frontmatter block, indented (nested) `model:` keys, and an empty `model:` value are not pins and do not trip the check. Alternatives rejected: scanning every kit-owned file for `model:` keys (broader than the invariant — a frontmatter key in a non-agent file has no override semantics, and future kit-owned files could carry legitimate `model` metadata); YAML-parsing the frontmatter (the stdlib ships no YAML parser, and a pin is a line shape, not a document — a regex over the frontmatter block is dependency-free and exact for the key-at-top-level shape).

### D5: Unit tests mirror the kit_release_gate_test.py structure
`tools/agent_pin_gate_test.py`, stdlib `unittest` only, the module loaded by file path (tools/ is not a package), scratch trees under the approved `/tmp/opencode` scratch area — no git and no network needed, because the check reads a working tree, not history. Cases: an active pin fails and the message names the file and the invariant section; a commented placeholder passes; warning comments pass; a `model:` mention outside the frontmatter block passes; a nested or empty-value `model:` passes; a clean agent directory passes; an unreadable manifest fails loudly; an agent directory not kit-owned per the manifest fails loudly; exit codes are 0 and 1; the manifest's agent-directory entry drives the scanned set. The suite runs in the **Maintainer toolchain** via the standing discovery invocation (`uv run python -m unittest discover -s tools -p "*_test.py"`); CI runs the check itself, not the suite — the repository has no Python-in-CI precedent to extend, and the tightly-asserting tests stay in the pinned uv toolchain.

### D6: The failure message names the file and carries a pasteable fix
On failure the check prints one FAIL line per offending file (path and line), a one-sentence statement of the invariant, and a pasteable fix: keep the placeholder `# model:` line commented and route per-actor models through project-local `opencode.json(c)` (`agents.<id>.model`), pointing at `docs/harnesses/opencode.md` § "What the Kit Guarantees". On success it prints a PASS verdict naming the scanned set — the `kit_release_gate.py` output pattern.

### D7: Maintainer docs record the gate; the divergence manifest records the artifacts
`docs/maintainer.md` gains a bullet in Repository Configuration beside the existing ADR-0015 invariant bullet, recording what the gate checks, where it runs, and what its failure means; the "Intentional Divergences" table gains a row for `.github/workflows/agent-pin-gate.yml` plus `tools/agent_pin_gate.py` as repo-local maintainer automation that never ships (the `kit-reminder.yml` and `tools/kit_release_gate.py` row patterns), and the `release.yml` row's description gains the pre-publish pin gate. The glossary term **Agent pin gate** lands in `glossary/technical.md` during implementation.

## Risks / Trade-offs

- [The push-to-`main` leg catches rather than blocks; only the pull-request leg blocks, and its force depends on required-check settings that live in GitHub, not the tree] -> the gate runs on both events per the issue's rule, the pull-request leg's failing status is the blocking surface, and the release-side gate (D3) backstops whatever slips past.
- [The detection regex could drift from OpenCode's frontmatter semantics — new key shapes, YAML quirks] -> detection targets the single verified shape (#60, OpenCode 2.4.4): a top-level uncommented `model:` key with a value; the harness doc records the verified version and the check's failure message points there. An OpenCode shape change re-opens detection, not the invariant.
- [A failing gate on an urgent kit change tempts a bypass] -> the pasteable fix names the compliant route (a project-local pin), so the remedy is a file edit away, not a policy argument.
- [Scanning only `.opencode/agent/` misses pins in future agent locations] -> the manifest is the ownership authority and the gate fails loudly if the agent directory is unclassified; a future kit restructure re-points one constant, and the manifest-derivation requirement keeps the copy list the single source.
- [The release-side gate runs only on the bump path] -> a release publishes only on a version bump; non-bump runs publish nothing, so there is nothing to refuse.
- [No Python-in-CI precedent exists, and the runner's preinstalled `python3` floats] -> the check is stdlib-only and uses no version-sensitive features, so any supported runner Python runs it; the unit tests stay in the pinned uv toolchain.

## Migration Plan

Apply in order: the check script and its unit tests first (test-driven per the apply guidance, with the spec scenarios as the acceptance frame), then the carrier workflow, then the release-workflow gate step, then the maintainer-docs bullet, the divergence-manifest rows, and the glossary term. The gate passes trivially on the current tree — only commented placeholders exist — so wiring it cannot redden existing branches. Rollback is reverting the change's commits; no adopter action, no kit-release coordination, and no migration for **Experiment repositories**. No in-force ADR is superseded; the adr step records a new ADR extending ADR-0010's enforcement pattern and closing ADR-0015's recorded follow-up.

## Open Questions

- Exact wording of the failure message's pasteable fix and the maintainer-docs bullet — tasks-phase detail; no open behavior question.
- The validator's strict mode remains unusable for fenced scenarios (existing known issue, ADR-0003); this change adds fenced scenarios in the same accepted style.
- No in-force ADR is revisited.
