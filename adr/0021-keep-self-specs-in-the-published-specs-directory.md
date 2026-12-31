# ADR-0021: Keep self-specs in the published specs directory with the spec index unfiltered

## Status

Accepted

## Date

2026-12-31

## Context and Problem Statement

The clarify-two-channel-docs change (#72) aligned the store's documentation with what it actually publishes: a **Store reference** injects an index of the referenced store's specs — unfiltered, verified against the OpenSpec Stores documentation — so connected **experiment repositories** receive every **self-spec** (kit releases, the docs site, governance, onboarding) alongside **common capability** specs as they land. That change deliberately deferred the mechanism question its alignment exposed: whether self-specs belong in `openspec/specs/` — the store's published, index-injected directory — at all. The question binds now: the store publishes only self-specs today, the common-capability workstream (#70) is in flight, and a placement decision made after the first common capability joins the unfiltered index risks re-editing the same pages twice. The constraints any answer must honor: `openspec validate` and the archive-merge conventions cover `openspec/specs/` (ADR-0003's gate); the four staged **reference content** roots include `openspec/specs/` (ADR-0014); ADR-0001 fixes the two channels and describes channel 1's cargo only as the generic "spec index"; and ADRs are immutable, so any future revisit records a superseding ADR.

## Considered Options

- Keep self-specs in `openspec/specs/` with the injected **spec index** unfiltered; the self-spec vs common capability distinction stays terminological (the glossary terms), not structural
- Relocate self-specs to a separate, non-canonical directory outside `openspec/specs/` (rejected — escapes `openspec validate`'s coverage and ADR-0014's staged reference roots, and grows a second spec tree the store must govern)
- Filter the injected index to common capability specs (rejected — the Stores injection is unfiltered by design; no filtering mechanism exists, and a custom filter would be new machinery the store must maintain against upstream behavior)
- Mark specs self vs common in `store.yaml` metadata for some future CLI-side filter (rejected — metadata without a consumer is speculative; the revisit triggers below cover the case)

## Decision Outcome

Chosen option: "self-specs stay in `openspec/specs/`; the **spec index** stays unfiltered", because the published directory's disciplines — the validation gate, the archive merge, the reference-content staging — are exactly the disciplines self-specs should keep; the distinction the decision turns on is already nameable in the glossary (**self-spec** vs **common capability**); and the injected index's cost to connected **experiment repositories** is one-line summaries plus fetch commands, not full spec text — self-specs riding the index give experiment maintainers visibility into how the store works. This decision binds future changes: none relocates self-specs out of `openspec/specs/` or introduces index filtering without a superseding ADR. It supersedes no in-force ADR — ADR-0001's channel-1 wording is the generic "spec index", so the decision records what the channel already carries.

### Consequences

- Good, because every published spec keeps the validation gate, the archive merge, and the staged reference corpus — one spec tree, one set of disciplines.
- Good, because connected **experiment repositories** see how the store works — governance, kit releases, the docs site — as context in their artifact workflows.
- Good, because the decision is order-agnostic against the first **common capability**'s landing: the index carries both categories alike either way.
- Bad, because the injected index grows with every **self-spec** — one-line noise in every connected experiment's artifact workflows, accepted.
- Bad, because the unfiltered property is upstream (beta) behavior, verified rather than controlled; the store cannot freeze it.
- Follow-up: revisit when **experiment repository** maintainers report index noise as a workflow problem, or when an OpenSpec CLI release offers native spec-index filtering — the revisit records a superseding ADR.
