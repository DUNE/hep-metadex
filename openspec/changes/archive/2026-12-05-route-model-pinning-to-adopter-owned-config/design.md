## Context

The **workflow scaffolding** ships four subagents whose `model` frontmatter is deliberately unset or commented out, so every actor inherits the session's default model. Contributors and adopters drive the kit through different **agent harnesses** against different model providers, so any pin committed to kit-owned files would break or silently override other deployments. Probe agents (OpenCode 2.4.4) verified the two load-bearing behaviors: a project-local `agents.<id>.model` entry merges with a model-free markdown agent and is actually served (variant suffixes resolve); a markdown frontmatter `model:` pin wins over a project-local entry and cannot be overridden without editing the kit-owned file.

Today nothing documents or protects the supported pinning path: `opencode.json.example` is a schema-only stub, personal configuration is untracked and committable by accident, `KIT-MANIFEST.yaml` assigns the paths no ownership class, and the **Documentation site** has no harness section. All fourteen repository ADRs are in force (none supersedes another); the constraining set is ADR-0008 (conventions route to kit layers), ADR-0009 (versioned kit releases reconciled by manifest classes), ADR-0007 (site builds from `docs/` in place), ADR-0014 (two-tier link rewrite), and ADR-0010 (kit-release containment before archive).

Stakeholders: kit maintainers (ship roles and the method, never models), contributors and adopter teams (pin per-task models against their own providers), and future harness documentation (Claude Code, Codex pages extend the same capability).

```mermaid
flowchart TD
    glob["Adopter global config (~/.config/opencode)<br/>providers, keys, default model"] --> sess["OpenCode session model resolution"]
    pin["Project-local opencode.json(c)<br/>per-actor model pins<br/>gitignored, never-touch"] --> sess
    kit["Kit-shipped agent files (.opencode/agent/)<br/>roles only, no pins, kit-owned"] --> sess
    sess --> out["Spawned actor runs on the pinned model"]
    bundle["Kit release bundle"] -->|"installs / fast-forwards kit-owned paths"| kit
    bundle -.->|"never-touch"| pin
```

- Boundaries: providers, keys, and the default model live in each person's global config; per-actor pins live in the repository's project-local config; the kit ships roles and documentation only.
- The resolution chain is frontmatter pin → project-local pin → session default; the kit participates only by keeping its files model-free.
- The kit bundle reaches kit-owned paths on install/update and, by the new never-touch class, explicitly leaves personal configuration alone.
- Assumption: the verified precedence holds for the OpenCode versions adopters run; the documentation records the verified version rather than claiming timelessness.

## Goals / Non-Goals

**Goals:**
- A supported, documented way for adopters to route per-task work to models of their choosing, in configuration the kit never touches.
- Manifest, gitignore, and template protection so personal configuration and credentials cannot ship or land in git by accident.
- A harness-agnostic capability with OpenCode as the first documented instance, published on the site and shipped in the kit.

**Non-Goals:**
- Model pins or provider references anywhere in kit-owned or cli-owned files.
- Harness pages beyond OpenCode; agent roles, system prompts, or permissions changes; enforcement policies or personal-config validation tooling.
- Any change to a user's global OpenCode configuration.

## Decisions

### D1: Model pins live in project-local `opencode.json(c)`, adopter-owned
Alternatives rejected: agent frontmatter (verified to override every deployment's project-local pin, and provider-specific IDs break heterogenous adopters); global-config-only (no per-repository routing, and the boundary this change protects disappears); a committed project `opencode.json` (couples all contributors to one provider). Project-local personal config is the only location that is simultaneously per-task, per-repository, and isolated from other contributors and adopters.

### D2: Kit-owned agent files stay model-free, with a warning at each placeholder
The two agent files carrying placeholder `# model:` lines get a comment-only warning that uncommenting overrides adopter configuration (`senior-dev.md` and `senior-qa.md` carry no model line). Alternative rejected: a tooling gate that fails on active pins in kit-owned agent files — valuable but explicitly out of scope; recorded as a follow-up candidate in Open Questions.

### D3: Manifest classifies every personal-config path explicitly
Four never-touch entries — `opencode.json`, `opencode.jsonc`, `.opencode/opencode.json`, `.opencode/opencode.jsonc` — plus kit-owned entries for `opencode.json.example` and `docs/harnesses/`. Alternative rejected: a glob pattern (`opencode.json*`); ADR-0009's reconciliation semantics are exact-path nesting with most-specific-wins, and patterns are untested in the kit tooling. Explicitness also keeps the "every path maps to exactly one class" scenario trivially true.

### D4: The example template is inert by construction
Everything except the `$schema` reference is commented out: the full pin mechanism with placeholder provider/model IDs and a provider block demonstrating `{env:VAR}` key substitution, plus a commented pointer to NRP's published client configurations covering the NRP-hosted-models case without live config. Alternative rejected: uncommented placeholder IDs — copied verbatim they would resolve-fail at spawn time, so "inert when copied" would be false.

### D5: The documentation's worked example links published provider documentation
The worked example links NRP's public client-configurations page (https://nrp.ai/documentation/userdocs/ai/llm-managed/client-configs/) with attribution, as the concrete instance for NRP-hosted models — the page publishes no credentials (its example reads the token from `NRP_API_KEY`) and also carries config sections for other harnesses, seeding the future per-harness pages. Linking commits nothing, keeps the kit provider-neutral, and avoids forking third-party content whose upstream rotates (NRP's lifecycle changelog). Alternatives rejected: embedding the published config verbatim — drift against the rotating catalog, licensing ambiguity in a kit-owned file, and one provider made to look canonical; a scrubbed, genericized derivative of the maintainer's config — the council-flagged scrub-scope question, superseded by the link, which needs no scrubbing at all. Confirmed by the maintainer.

### D6: Nav gains a top-level "Agent Harnesses" section after Getting Started
One page titled OpenCode at `harnesses/opencode.md`; section and page titles in `zensical.toml` configuration, no page front-matter (per the `docs-site` requirement); cross-links from `docs/index.md` (Where to start) and `docs/setup.md` (Agent-Assisted Bootstrap). Alternatives rejected: nesting under Getting Started (the adoption path becomes a tool list as harnesses grow); a single combined harness page (does not scale per harness).

### D7: Two new glossary terms land during implementation
**Agent harness** and **model pin** enter `glossary/technical.md` during apply; every artifact carries its glossary-reference companion per convention.

### D8: Gitignore entries are anchored and documented as accident-prevention
Four anchored entries (root and `.opencode/`, both extensions). The documentation states the limits: gitignore does not untrack already-committed files and no defense against deliberate `git add -f`.

## Risks / Trade-offs

- [The frontmatter-precedence invariant is verified against OpenCode 2.4.4 only] -> the harness doc records the verified version; re-verify when the pinned OpenCode expectations change.
- [A future kit change reintroduces an active pin in an agent file] -> warning comment at each placeholder; a `harness-model-config` scenario pins the invariant; follow-up lint gate recorded in Open Questions.
- [Gitignore offers false security] -> documented limits plus the migration note for repositories that already committed personal config.
- [Four explicit manifest entries grow the copy list] -> accepted for exactness over pattern-matching risk (D3).
- [The worked example depends on NRP's published page staying put] -> external links are not fetch-checked (two-tier rewrite policy), so a moved page degrades silently; the attribution names the source so a moved page remains findable, and the kit-owned doc embeds nothing that rots.
- [Docs content drifts from verified behavior] -> spec scenarios pin the required content; the strict site build validates links.

## Migration Plan

Apply in order: gitignore entries first (protects the working tree immediately), then the example template, manifest, glossary entries, harness doc, nav and cross-links, maintainer-doc bullet, and the agent-file comments. The strict Zensical build and `openspec validate` gate the result; the kit-release gate (ADR-0010) requires a published **Kit release** before archive. Existing **experiment repositories** are unaffected until they update the kit; a repository that already committed an `opencode.json` removes it manually (gitignore never untracks). Rollback is reverting the change's commits and re-releasing; no adopter action is required either way.

## Open Questions

- Follow-up candidate (deliberately out of scope): a validation gate that fails on active `model` pins in kit-owned agent files.
- The validator's strict mode remains unusable for fenced scenarios (existing known issue, ADR-0003); this change adds fenced scenarios in the same accepted style.
- No in-force ADR is revisited; the adr stage records a new ADR extending ADR-0008's layer routing with the adopter-owned configuration layer.
