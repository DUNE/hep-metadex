# Kit Releases Specification

## MODIFIED Requirements

### Requirement: KIT-MANIFEST ownership classes
The kit bundle SHALL carry a machine-readable KIT-MANIFEST mapping every copy-list path to exactly one ownership class: CLI-owned (`.opencode/skills/` and the CLI-delivered command files under `.opencode/commands/` — refreshed via the OpenSpec CLI, never kit-copied over), kit-owned (`.opencode/agent/`, `.agents/skills/`, the schema copy, `docs/intent-prompt-guidelines.md`, `docs/harnesses/`, `opencode.json.example`, host-conditional `.github/` files, and the kit's own `hep-metadex-*` command files under `.opencode/commands/`), merge-guidance (`AGENTS.md`), and never-touch (`openspec/config.yaml` and the personal OpenCode configuration files `opencode.json`/`opencode.jsonc`). Entries MAY nest — a per-file entry inside a directory entry — and when several entries match a path, the most specific matching path SHALL win.

#### Scenario: Every copy-list path carries an ownership class

```gherkin
Given the KIT-MANIFEST inside a kit release bundle
When a reader or tool inspects the manifest
Then every copy-list path maps to exactly one of the four ownership classes
```

#### Scenario: CLI-owned paths direct refresh through the CLI

```gherkin
Given the manifest's CLI-owned entries for .opencode/commands/ and .opencode/skills/
When an adopter reads those entries
Then they direct refresh through the OpenSpec CLI rather than a kit copy
```

#### Scenario: A kit-owned command wins inside a cli-owned directory

```gherkin
Given the manifest's per-file kit-owned entry for .opencode/commands/hep-metadex-bootstrap.md
And the manifest's cli-owned directory entry for .opencode/commands/
When a reader or tool resolves the command file's ownership class
Then the per-file kit-owned entry wins as the most specific matching path
And the CLI-delivered opsx-* files in the same directory stay cli-owned
```

#### Scenario: Personal OpenCode configuration is never-touch

```gherkin
Given the manifest's never-touch entries for opencode.json and opencode.jsonc
When a reader or tool resolves those paths' ownership class
Then both personal configuration files map to never-touch alongside openspec/config.yaml
```

#### Scenario: The example template and harness docs ship kit-owned

```gherkin
Given the manifest's kit-owned entries for opencode.json.example and docs/harnesses/
When a reader or tool resolves those paths' ownership class
Then both map to kit-owned and fast-forward on kit updates unless the adopter records an intentional divergence
```
