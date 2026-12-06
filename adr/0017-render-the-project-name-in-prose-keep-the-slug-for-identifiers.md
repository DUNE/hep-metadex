# ADR-0017: Render the project name in prose while every identifier keeps the repo slug

## Status

Accepted

## Date

2026-12-05

## Context and Problem Statement

The repo slug `hep-metadex` is load-bearing wherever it is an identifier: GitHub and Pages URLs, the **org-neutral** **OpenSpec Store** id (ADR-0002), `--store` and `--id` CLI values, config values, file paths, the `/hep-metadex-bootstrap` command and its checksummed release asset (ADR-0012), the `hep-metadex-*` command namespace, and the pyproject name. But the repository's prose borrowed the slug everywhere a project name belongs: a case-insensitive survey on 2026-12-04 found 166 slug-matching lines across 28 non-archived markdown files and zero occurrences of the project's name, "HEP Metadex" — so HSF evaluators and adopter maintainers, the audience the README, the **documentation site**, and its reference mirror exist for, met an identifier standing in for a brand on every page, the site chrome included. The tension is structural: the slug must never change (registrations, URLs, and checksums depend on it byte-for-byte), while the project's readable name must appear where humans read.

## Considered Options

- Prose renders the project name "HEP Metadex"; every functional identifier keeps the slug, adjudicated by syntax and context
- Keep the slug everywhere (status quo — rejected: the project has a name and it appears nowhere; evaluators read an identifier as a brand, and the **HSF affiliation** checklist's "suitable name" row deserves to present the name it is asking about)
- Rename the identifiers to match the brand too (rejected: breaks every URL, the registered store id, command names, checksummed asset filenames, and the namespace — massive breaking churn against ADR-0002's org-neutral id and ADR-0012's release-asset contract, for zero reader benefit)
- Maintain a per-file naming map alongside the docs (rejected: a map rots as the corpus lives; a rule by syntax and context scales with it)

## Decision Outcome

Chosen option: "prose renders the project name, identifiers keep the slug", because the two spellings do different jobs and both survive only if the boundary is explicit: narrative prose — headings, sentences, table prose, list items, spec requirement bodies, Mermaid display labels, and comments inside fenced config examples — names the project "HEP Metadex", while every occurrence that functions as an identifier stays `hep-metadex` byte-for-byte: URLs, the store id, CLI flag values, config values, file paths, command names, asset filenames, the pyproject name, the `hep-metadex-*` namespace, and quoted CLI/doctor output. Occurrences that name a machine artifact by id — the store registration, a doctor reference, Given/Then identity steps in specs, literal-content labels — keep the slug even where they read like prose, because the machine prints the id. Reader-facing brand chrome rides ADR-0013's config-only lane (the `site_name` setting), URLs keep the slug, and kit-owned files follow the same rule — so a brand edit inside a kit-owned file is a kit change and rides the release discipline (ADR-0009/ADR-0010).

### Consequences

- Good, because readers see one consistent project name across the README, the **documentation site**, and its reference mirror, while every URL, id, command, and checksum they rely on keeps working unchanged.
- Good, because the rule is teachable and scales: future changes write "HEP Metadex" in prose and take the slug for new identifiers without re-deriving the policy.
- Good, because the identifier surface stays auditable — after any change, a survey for the slug returns only identifiers and identity contexts by construction.
- Bad, because the boundary needs judgment in identity contexts; the rule must be learned, and a well-meant "fix" can touch a load-bearing id.
- Bad, because brand text inside kit-owned files costs a **kit release** every time it changes (accepted: that is ADR-0009's discipline doing its job).
- Follow-up: none — the glossary gains no term for a proper noun, and the change first applying this policy (#61) carries its per-line adjudication in its own design.
