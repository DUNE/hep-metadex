# Bootstrap Command Specification

## REMOVED Requirements

### Requirement: Kit-shipped command
**Reason**: The requirement's carriage clause and its *A template install carries the command* scenario describe the superseded template-install mechanism — ADR-0009 replaced unpinned template installs with versioned kit releases — and the pinned OpenSpec CLI's MODIFIED semantics cannot drop or retitle a scenario, so the block is replaced wholesale under a mechanism-neutral name; the CLI forbids re-adding a removed requirement under its old name.
**Migration**: None for consumers — the requirement is re-added in this same change as *Kit command carriage* with the carriage wording aligned to the versioned **kit release**; the command's file path, namespace rationale, and kit-bundle carriage are unchanged.

## ADDED Requirements

### Requirement: Kit command carriage
The `/hep-metadex-bootstrap` command SHALL ship in the **workflow scaffolding** as an OpenCode command file at `.opencode/commands/hep-metadex-bootstrap.md` — zero-runtime agent instructions, not a script — carried in the kit bundle so it flows to **experiment repositories** by versioned **kit release**. The `hep-metadex` prefix keeps the kit's commands out of the bare `metadex-*` namespace adopters may claim for their own commands, and disambiguates them from the CLI-delivered `/opsx-*` lifecycle commands.

#### Scenario: The command ships in the kit bundle

```gherkin
Given a kit release bundle assembled after this change
When a reader lists the bundle's contents
Then it contains .opencode/commands/hep-metadex-bootstrap.md alongside the CLI-delivered command files
```

#### Scenario: A kit release install carries the command

```gherkin
Given an experiment repository receiving the kit from a versioned kit release
When the install completes
Then the repository's agent harness offers the /hep-metadex-bootstrap command
```
