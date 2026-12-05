# ADR-0015: Route model pinning to adopter-owned configuration

## Status

Accepted

## Date

2026-12-05

## Context and Problem Statement

The **workflow scaffolding** ships agent roles — system prompts and permissions — that contributors and adopters drive through different **agent harnesses** against different model providers. Model selection is therefore per-deployment, but ADR-0008's routing rule covers only kit-carried layers (schema, config rules, skills, commands, the guidelines doc, host-conditional `.github/`) and is silent on where per-deployment runtime configuration lives. Verified against OpenCode 2.4.4 (#60): an agent-file frontmatter `model:` pin overrides every deployment's project-local configuration and cannot be overridden without editing the kit-owned file, while a project-local `agents.<id>.model` pin merges with a model-free agent and is actually served. So placement is not a soft preference — a **model pin** committed to a kit-owned file is a hard override of every adopter's configuration, and a provider-specific identifier there breaks for anyone without that provider.

## Considered Options

- Kit-owned agent files carry model pins (frontmatter)
- Global-configuration-only model selection, no project-level routing
- A committed project-level `opencode.json` as shared repository policy
- Adopter-owned project-local configuration: kit-owned agent files stay model-free, pins live in gitignored never-touch project-local config, and the supported method ships as kit-owned documentation

## Decision Outcome

Chosen option: "adopter-owned project-local configuration", because it is the only placement that is simultaneously per-task, per-repository, and isolated from other contributors and adopters. ADR-0008's routing gains a seventh category — adopter-owned configuration — which the kit never ships, installs, or fast-forwards: the mirror image of the kit-carried layers. The kit ships roles and the documented method; each deployment owns its models. The kit manifest classifies the personal configuration paths never-touch, the repository gitignores them, and the frontmatter-override invariant is documented (with its verified version) so the hazard is read about rather than discovered.

### Consequences

- Good, because per-task model routing becomes a documented capability that each contributor and adopter configures against their own provider, with zero side effects across the boundary.
- Good, because kit-owned files stay provider-neutral by construction, and future harness documentation (Claude Code, Codex) extends the same `harness-model-config` capability rather than re-arguing placement.
- Good, because the rule extends ADR-0008 rather than superseding it: adopter-owned configuration is a new layer category, not a change to the six kit-carried ones.
- Bad, because the model-free invariant is enforced by convention — comment warnings at the placeholder lines and spec scenarios — until a validation gate exists; a future kit change could silently reintroduce a pin.
- Bad, because the override-precedence invariant is verified against OpenCode 2.4.4 only; it is version-dependent behavior that the documentation must carry with its version, not as a timeless guarantee.
- Follow-up: a validation gate that fails on active `model` pins in kit-owned agent files is a recorded candidate; harness pages for other harnesses arrive as separate changes extending the capability.
