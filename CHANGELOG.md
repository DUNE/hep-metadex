# Changelog

All notable changes to the HEP Metadex workflow scaffolding (the kit) are
documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the kit adheres to [Semantic
Versioning](https://semver.org/spec/v2.0.0.html); every entry references its
change issue. The version number speaks about the kit only — changes
confined to specs, changes, non-kit docs, or repo-local tooling never drive
a release
([ADR-0009](adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md)).
There is no Unreleased section: a kit-altering change bumps the version and
lands its changelog entry in the same change, and the release cuts when
that change merges to `main`.

## [1.2.4] - 2026-12-31

### Added
- Agent pointer to the docs style guide in `AGENTS.md` (#106): docs-writing agent sessions follow `docs/style-guide.md` — the repo-local rule set the 2026-12-23 readability audit produced, carried as a governed document with a wiring self-spec. The pointer rides a merge-guidance file: an adopter whose repository carries no guide drops or repoints the line at hand-merge time — the guide itself is repo-local and not kit-shipped.

## [1.2.3] - 2026-12-24

### Added
- OpenCode harness guidance for delegated subagent work (#110): `docs/harnesses/opencode.md` adds a Bounding Subagents with Step Caps section — agent `steps` caps as adopter-owned project-local tuning, with the bounded artifact agents (`senior-qa`, `adversarial-author`, `adversarial-reviewer`) capped around 10–12 steps, `senior-dev` left uncapped, and the final step removing tools to force a text summary — plus a Session warming efficiency lever (global-config keep-alives holding an idle parent session's provider prompt cache open while subagents run, with token-cost caveats, verified against OpenCode 2.6.7) and a Session Resilience section (client disconnects do not stop service-owned sessions; service restarts abort in-flight runs; interrupted subagents resume by session ID; `cli.json` notifications surface background completions).
- Credential-reference guidance across the kit's OpenCode artifacts (#110): the harness doc and `opencode.json.example` show both `{env:VAR}` and `{file:path}` reference forms and warn that a provider `env` field lists environment-variable names — a literal key pasted there silently delivers nothing. The template stays inert when copied, now with commented `steps` examples on the bounded agents and a closing pointer to global-side session warming and terminal notifications.

## [1.2.2] - 2026-12-06

### Fixed
- Kit-shipped prose now names the project "HEP Metadex" (#61): the `/hep-metadex-bootstrap` command file's prose mentions rename to the project name while every identifier it carries — the command name, the `hep-metadex-bootstrap.md` asset filename, the store id, URLs, and quoted doctor output — keeps the slug `hep-metadex` byte-for-byte; the release republishes the standalone command asset from the same renamed source, same filename with a new checksum.

## [1.2.1] - 2026-12-05

### Added
- Adopter-owned model pinning for OpenCode (#60): kit-owned agent files ship without model pins — a frontmatter pin would override every adopter's project-local configuration — and the supported method ships as the new kit-owned harness documentation `docs/harnesses/opencode.md` (the global-versus-project configuration split, the pin workflow, the override invariant verified against OpenCode 2.4.4, variant levers, and an attributed link to NRP's published client configurations as the worked example).
- The inert `opencode.json.example` template (#60): per-actor pin examples with placeholder provider/model IDs and `{env:VAR}` credential references — nothing uncommented except `$schema`, so a verbatim copy configures nothing. Newly kit-owned and shipped.
- Six `KIT-MANIFEST.yaml` ownership-class entries (#60): the personal OpenCode configuration files (`opencode.json`/`opencode.jsonc`, at the repository root and under `.opencode/`) classified never-touch — never bundled, installed, or fast-forwarded — and `opencode.json.example` plus `docs/harnesses/` classified kit-owned.
- Warning comments above the placeholder `# model:` lines in the adversarial agent files (#60): uncommenting a pin there overrides every adopter's project-local configuration; kit-owned files stay model-free.

## [1.2.0] - 2026-12-04

### Added
- The **human review gate** in the `openspec-git-discipline` skill: before any implementation PR merges to `main`, the agent presents the PR — link, checks status, change summary — and waits for explicit, merge-time user approval (#57). A task-list instruction to merge is never that authorization, the gate applies to every change type without exception, and the planning-PR flow keeps its ask-first behavior. Adopter agents inherit a hard stop before implementation merges on their next scaffolding sync. The skill's consent rule is sharpened to match (an approved task-list step is not the ask), a Red Flag names the autonomous-merge shape, and a task-list authoring note makes future `tasks.md` phrase the implementation-PR step as open-and-gate, with merging as the user-gated step.

## [1.1.0] - 2026-11-20

### Added
- The `/hep-metadex-bootstrap` command — the kit's first kit-owned command, automating the documented agent-assisted bootstrap prompt end to end: prerequisites check against the release's declared CLI pin, `openspec init`, checksum-verified kit install from a versioned release (latest by default, pin-able), host-conditional GitHub files, config authoring with the store reference, doctor to green (#9).
- The bootstrap one-liner: each release now publishes the command file as a standalone, checksummed asset (`hep-metadex-bootstrap.md`) covered by `SHA256SUMS`, fetched pre-scaffolding from `releases/latest` and handed to the agent (#9).
- A per-file `KIT-MANIFEST.yaml` entry marking the command kit-owned inside the CLI-owned commands directory, with most-specific-matching-path precedence; bundle assembly derives from the manifest and drops entries nested inside another entry (#9).

## [1.0.1] - 2026-11-19

### Fixed
- Unified the `actions/checkout` pin at `@v7` across the repository's workflows: the kit-shipped spec-validation workflow (`validate.yml`) moves `@v4` → `@v7`, matching `docs.yml` and `kit-reminder.yml` — the same coordinated move the repo-local `release.yml` carries source-side (#44).

## [1.0.0] - 2026-11-12

### Added
- Versioned kit releases: the kit publishes as a semantically versioned, checksum-verified bundle per release, with `SHA256SUMS` and the required OpenSpec CLI version declared (#34).
- `.metadex-kit`: the kit version file — source-side release trigger, shipped verbatim in the bundle as each install's provenance stamp (#34).
- `KIT-MANIFEST.yaml`: the kit's per-path bill of materials with ownership classes (cli-owned, kit-owned, merge-guidance, never-touch) (#34).
- A repo-local release workflow that tags `vX.Y.Z` on a version bump, assembles the kit bundle, and sources each GitHub release body from this changelog (#34).
- Kit release consumption documentation with manual checksum verification (#34).

[1.0.0]: https://github.com/DUNE/hep-metadex/releases/tag/v1.0.0
[1.0.1]: https://github.com/DUNE/hep-metadex/releases/tag/v1.0.1
[1.1.0]: https://github.com/DUNE/hep-metadex/releases/tag/v1.1.0
[1.2.0]: https://github.com/DUNE/hep-metadex/releases/tag/v1.2.0
[1.2.1]: https://github.com/DUNE/hep-metadex/releases/tag/v1.2.1
[1.2.2]: https://github.com/DUNE/hep-metadex/releases/tag/v1.2.2
