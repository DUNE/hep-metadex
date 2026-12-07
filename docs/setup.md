# Setup

How the HEP Metadex [OpenSpec Store](../glossary/technical.md) is laid out,
and how an [experiment repository](../glossary/domain.md) connects to it.
For the shortest path, use the [README quick start](../README.md#quick-start);
this document explains each piece and covers two documented variants of that
path: adopting into an existing repository and agent-assisted bootstrap.

## The Two Channels

Content reaches an experiment repository through two independent channels
([ADR-0001](../adr/0001-serve-experiments-via-readonly-store-references.md)):

1. **Specs flow through the OpenSpec Store, read-only.** The store's
   [common capability](../glossary/domain.md) specs are never copied into
   experiment repositories. A [Store reference](../glossary/technical.md)
   declaration injects the store's [spec index](../glossary/technical.md) —
   one-line summaries plus fetch commands — into artifact workflows, and the
   agent fetches a spec with `openspec show <spec-id> --type spec --store
   hep-metadex` only when a change needs it.
2. **[Workflow scaffolding](../glossary/technical.md) flows by versioned
   [kit release](../glossary/technical.md).** The schema, skills, commands,
   subagents, and agent guidance replicate by installing a semantically
   versioned, checksum-verified release bundle at bootstrap time — and, on
   GitHub hosts, the bundle also carries the spec-validation workflow and the
   issue form
   ([ADR-0005](../adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md)).
   The store never distributes them — store references inject the spec index
   only — and experiments need the kit in their own tree regardless
   ([ADR-0009](../adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md)).

```mermaid
flowchart LR
    subgraph HM["HEP Metadex — the OpenSpec Store"]
        ROOT["hep-metadex/"]
        STORE[".openspec-store/store.yaml<br/>store identity: the org-neutral id"]
        OS["openspec/"]
        SPECS["specs/"]
        CHANGES["changes/"]
        subgraph KIT["workflow scaffolding — what the kit release bundle installs"]
            K1[".agents/skills/"]
            K2[".opencode/<br/>(commands and agent definitions)"]
            K3["openspec/schemas/intent-driven/"]
            K4["AGENTS.md"]
            K5["docs/intent-prompt-guidelines.md"]
            K6[".github/workflows/validate.yml<br/>(GitHub hosts only)"]
            K7[".github/ISSUE_TEMPLATE/<br/>(GitHub hosts only)"]
            K8[".metadex-kit + KIT-MANIFEST.yaml<br/>(version + bill of materials)"]
        end
        ROOT --- STORE
        ROOT --- OS
        OS --- SPECS
        OS --- CHANGES
    end
    subgraph EX["your experiment repository"]
        CFG["openspec/config.yaml<br/>references: hep-metadex"]
    end
    SPECS ==>|"channel 1 — read-only spec index injection"| CFG
    KIT ==>|"channel 2 — versioned kit release at bootstrap"| EX
```

Because the channels are separate, an experiment's own specs and changes stay
in its repository, and improvements to common capability specs route to the
store explicitly via [write-back](../glossary/domain.md) (see
[usage.md](usage.md#write-back-improving-a-common-capability)).

The channel split also routes new content. Behavior shared across
experiments rides the store as a common capability spec, proposed via
write-back; workflow machinery — the schema, stage rules, skills, commands,
and host-conditional automation — rides the kit layers
[ADR-0008](../adr/0008-route-workflow-conventions-to-kit-layers.md) assigns
and reaches experiments through the kit release channel; material that
belongs to a single repository, such as HEP Metadex's own documentation,
rides neither. [CONTRIBUTING.md](../CONTRIBUTING.md)'s "Where Decisions
Live" states the same routing rule for contributors.

## OpenSpec Store Layout

A store is a standalone OpenSpec repository registered per machine. The
HEP Metadex store is this repository:

| Path | Role |
|------|------|
| `.openspec-store/store.yaml` | Store identity metadata: `version: 1` and the [org-neutral](../glossary/domain.md) id `hep-metadex` |
| `openspec/specs/` | The store's published specifications — its [self-specs](../glossary/technical.md) today, with [common capability](../glossary/domain.md) specs joining them as they land |
| `openspec/changes/` | In-flight store changes, self-spec and common-spec alike (`openspec/changes/archive/` holds completed ones) |
| `openspec/schemas/intent-driven/` | The local schema copy, part of the workflow scaffolding |
| `.metadex-kit` | The kit version file — source-side it triggers the release workflow; installed from a [kit release](../glossary/technical.md) it is the experiment's provenance stamp ([ADR-0009](../adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md)) |
| `KIT-MANIFEST.yaml` | The kit's bill of materials: every copy-list path with its ownership class and refresh route |
| `CHANGELOG.md` | The kit changelog — the single source of GitHub release bodies (repository documentation, never shipped in the bundle) |
| `.agents/`, `.opencode/`, `AGENTS.md`, `docs/` | Workflow scaffolding and the kit-shipped parts of `docs/` (the kit release channel); the rest of `docs/` is repo-local documentation |

The registered content of the store is its specs and changes — that is what
`--store hep-metadex` routes to and what a [Store reference](../glossary/technical.md)
injects.

Registration is per machine and lives outside any repository, so nothing in
an experiment repository can register the store for you. Every experiment
config declares the store's clone URL so `openspec doctor` can print a
pasteable fix on machines where the store is not registered yet:

```console
$ openspec doctor
References
  - hep-metadex: Referenced store 'hep-metadex' is not registered on this machine.
    Fix: git clone -- https://github.com/DUNE/hep-metadex.git '~/openspec/hep-metadex' && openspec store register '~/openspec/hep-metadex' --id hep-metadex
```

## Experiment Repository Configuration

An experiment repository declares its connection in its own
`openspec/config.yaml` — a read-only `references:` block naming the store by
id, with the clone URL as advisory data for the doctor fix above:

```yaml
schema: intent-driven

# Read-only connection to the HEP Metadex OpenSpec Store.
# Never add a `store:` line here: this experiment's specs and changes stay
# in this repository, and common-capability improvements route to the store
# explicitly with `--store hep-metadex`.
references:
  - id: hep-metadex
    remote: https://github.com/DUNE/hep-metadex.git

context: |
  Tech stack: <your real stack — see "Adopting into an existing repository">
  We use conventional commits; every commit references its change's issue number as a (#N) subject suffix; Closes #N appears only in the archive-phase commit
  Domain: <your experiment's metadata management domain>

rules:
  proposal:
    - Must use grill-me skill
    - Must use adversarial-authoring skill
    - Must use glossary skill
  design:
    - Must use c4-diagrams skill
    - Must use glossary skill
  adr:
    - Must use architectural-decision-records skill
  specs:
    - Must use spec-as-source skill
  tasks:
    - Must use spec-as-source skill
```

The `store:` line is deliberately absent, and must stay absent: it routes
**every** artifact into the store, which would centralize the experiment's
planning ([ADR-0001](../adr/0001-serve-experiments-via-readonly-store-references.md)).
With the `references:` block instead:

- `openspec doctor` reports the store reference as ok (or prints the
  clone-and-register fix).
- Artifact workflows gain the store's spec index as read-only context.
- Changes created without `--store` land in the experiment's own
  `openspec/changes/`; `--store hep-metadex` routes a change to the store.

The `context` block is the experiment's own: describe the real domain and
tech stack, since artifact workflows read it on every stage. Stage rules
above mirror HEP Metadex; comment out a rule to lighten a stage.

The [DUNE Metadex configuration](https://github.com/DUNE/dune-metadex/blob/main/openspec/config.yaml)
is the canonical worked example — it is the configuration the quick start was
verified against.

## Adopting into an Existing Repository

The plumbing is identical for a repository that already has code, and it is
additive: scaffolding install, config with the
[Store reference](../glossary/technical.md), doctor green — existing code and
CI untouched.

What differs is the first change. A greenfield repository starts from its
first feature; an existing repository starts **characterization-first**:

1. **Spec the seams as they behave today.** Identify the capability seams the
   coming refactor will touch, and spec each one in a change whose scenarios
   describe current behavior — agents draft from the code, humans review.
   These specs are the contract that proves the refactor changes nothing
   observable.
2. **Record the real tech stack.** Put the actual stack in `context:` and the
   acceptance stack (`stack: javascript` or `stack: python`) in
   `openspec/config.yaml`, so the acceptance tooling scaffolds the right
   runner.
3. **Scaffold the acceptance suite against the bootable application**, and
   lock in current behavior with a green suite before touching anything.
4. **Run refactor changes through the standard lifecycle**
   ([usage.md](usage.md#the-change-lifecycle)) with the suite green at every
   apply.

## Agent-Assisted Bootstrap

`/opsx-new` and `/opsx-propose` deliberately stop in repositories without an
OpenSpec root — they are change workflows, and there is nothing to attach a
change to yet. The paths below are the on-ramp: they get a repository from
nothing to a connected root without writing a change.

**Machine prerequisites** (verify before starting; the command re-checks
the CLI and store-registration items itself):

- [ ] OpenSpec CLI installed and pinned to 1.16.0 (`openspec --version`) —
      see [usage.md](usage.md#cli-version-pinning-and-upgrades) for why the
      version is pinned and how to upgrade.
- [ ] An agent harness with the `/opsx-*` lifecycle commands (OpenCode with
      the installed `.opencode/`, or the equivalent entry points for your
      tool — the CLI generates them via `openspec init --tools <tools>`).
- [ ] The HEP Metadex store cloned and registered:
      `git clone https://github.com/DUNE/hep-metadex.git ~/openspec/hep-metadex`
      then `openspec store register ~/openspec/hep-metadex --id hep-metadex`
      (`openspec store list` must show it).

**Primary path — the `/hep-metadex-bootstrap` command.** The bootstrap
ships as a kit command, and an uninitialized repository has no kit yet —
the chicken-and-egg the one-liner resolves. Fetch the command file from
the latest kit release and hand it to your agent (run in the repository
root):

```bash
curl -fsSL -o hep-metadex-bootstrap.md https://github.com/DUNE/hep-metadex/releases/latest/download/hep-metadex-bootstrap.md
```

Then ask your agent to follow the fetched file (in OpenCode: "Follow the
instructions in hep-metadex-bootstrap.md"). The command automates the
documented prompt below end to end, for greenfield and brownfield
repositories alike: it verifies the prerequisites — including the OpenSpec
CLI version against the release's declared pin, read from the verified
bundle itself — fetches the release's bundle, command asset, and SHA256SUMS
and verifies them before extracting, handles the host-conditional GitHub
files, writes the config with the store reference, and iterates
`openspec doctor` to green. It installs the latest release by default, or a
pinned one when you name a version (`/hep-metadex-bootstrap 1.1.0`). The
one-liner's own fetch rides HTTPS; the command re-fetches and verifies
every artifact it consumes against the release's SHA256SUMS.

**Fallback — the documented prompt.** The prompt below is the
specification the command automates: it stays in full as the manual path
and the contract the command must not drift from (valid for greenfield and
brownfield repositories alike — paste it to your agent in the repository
root):

```text
Bootstrap this repository onto the HEP Metadex OpenSpec workflow.

First verify the prerequisites and stop with a clear report if any are missing:
- OpenSpec CLI 1.16.0 (`openspec --version`)
- The HEP Metadex store registered on this machine (`openspec store list` shows
  hep-metadex and its checkout location)

Then bootstrap this repository:
1. Run `openspec init` for the agent tools this repository uses.
2. Install the workflow scaffolding from the latest HEP Metadex kit release:
   fetch SHA256SUMS and the assets it lists — the bundle and the
   hep-metadex-bootstrap.md command file — from
   https://github.com/DUNE/hep-metadex/releases/latest, verify them all
   with `sha256sum -c`, and extract the bundle in the repository root —
   the bundle lays the kit out at its natural paths, including the
   `.metadex-kit` provenance stamp and `KIT-MANIFEST.yaml`. If this
   repository already has an `AGENTS.md`, merge the kit's pointers into it
   rather than overwriting — the manifest marks it merge-guidance.
3. Handle the host-conditional GitHub files — spec-validation CI and the
   issue form — conditional on this repository's host.
   - GitHub-hosted: confirm the extraction placed
     `.github/workflows/validate.yml` and `.github/ISSUE_TEMPLATE/`
     (`change.yml` and `config.yml`) from the bundle.
   - Hosted elsewhere: remove the extracted `.github/` kit files and wire
     the equivalent gate into this repository's own CI — run
     `openspec validate --all` over all specs and changes and fail unless
     it reports `valid: true`, with the OpenSpec CLI pinned to the version
     the release declares — and replicate the intent-material issue
     convention in this host's own issue tracker (see
     docs/intent-prompt-guidelines.md in the HEP Metadex store). No
     implementation is provided for other hosts.
4. Write `openspec/config.yaml` with: `schema: intent-driven`; a
   `references:` block naming the HEP Metadex store id and remote
   (https://github.com/DUNE/hep-metadex.git); a `context:` block describing
   this repository's real domain and tech stack; stage rules mirroring
   HEP Metadex. Do NOT add a `store:` line — this repository keeps its own
   specs and changes.
5. Iterate `openspec doctor` until it reports the hep-metadex reference as ok.

Do not create a change, and do not write any implementation code. If this
repository already has code, record its real tech stack in `context:` and
note that the first change here should be characterization-first (see
docs/setup.md in the HEP Metadex store). Finish by reporting what you
installed and the final `openspec doctor` output.
```

The CI and issue-form steps are conditional on the host
([ADR-0005](../adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md)):
GitHub-hosted repositories copy the provided files verbatim, while
repositories on other hosts wire the equivalent `valid: true` gate and
replicate the issue-authoring convention in their own tooling — the kit
ships GitHub implementations only. DUNE Metadex landed the workflow as [its
own issue and PR](https://github.com/DUNE/dune-metadex/pull/4) and the
issue form as [its own issue and
PR](https://github.com/DUNE/dune-metadex/pull/6) before this documentation
claimed them as steps.

The fresh-repository quick start in the README is the verified dogfood path —
those exact steps were performed on [DUNE Metadex](https://github.com/DUNE/dune-metadex). The existing-repository and
agent-assisted sections above are documented variants of the same plumbing,
not different mechanisms.

Once a repository is bootstrapped, OpenCode users can also configure
per-task models — each agent pinned to a model of their choosing, in
configuration the kit never touches — as
[harnesses/opencode.md](harnesses/opencode.md) documents.
