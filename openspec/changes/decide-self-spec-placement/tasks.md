> Verification approach for this change (design D2–D5; issue #87 rules): this
> change carries two delta specs (it does not declare `skip_specs`), but the
> repository is a zero-runtime specification repository with no bootable
> application for an acceptance runner — acceptance-suite scaffolding stays
> deferred (the #20 precedent, ADR-0006). Verification is the validation gate
> (`valid: true`, non-strict per ADR-0003 — the fenced-Gherkin step warnings
> are its documented known issue), the strict docs build, the repo Mermaid
> lint, and the deliverables sweep in group 2. BDD zone rules: the doc edits
> (`README.md`, `docs/index.md`, `docs/governance.md`) are code zone (outside
> `openspec/`), each edit landing its own conventional commit with the `(#87)`
> suffix; the durable ADR-0021 and its companion (authored at the adr stage)
> land their own code-zone commit on the issue branch with the planning work,
> per the ADR-0020 precedent; the delta specs and planning artifacts are specs
> zone; `tasks.md` is zone-neutral.

## 1. Governance and intros alignment (code zone)

- [x] 1.1 Generalize the `docs/governance.md` Decision Rights row's subject (design D4) — the row names the store's specs and changes, **self-specs** and **common capability** specs alike, keeping the parenthetical (the store's `openspec/specs/` and `openspec/changes/`) and the decider unchanged (store maintainers; **write-back** stays the proposal path for common capability improvements), **org-neutral** per ADR-0002 with prose rendering "HEP Metadex" per ADR-0017; commit as `docs(governance): name both published spec categories in decision rights (#87)`
- [x] 1.2 Add the store-purpose qualifier to the `README.md` intro (design D5) — the phrase "a standalone, registered OpenSpec repository whose common capability specifications any experiment can consume read-only" gains a qualifier acknowledging the store's **self-specs** alongside its **common capability** specs, duplicating neither the existing self-specs sentence nor the launch sentence (#70 owns that rewrite), keeping the phrase's glossary links, prose per ADR-0017; commit as `docs(readme): qualify the store-purpose phrase with the self-spec category (#87)`
- [x] 1.3 Add the same store-purpose qualifier to the `docs/index.md` intro (design D5), matching the README's qualifier with `../`-prefixed glossary links; commit as `docs(site): qualify the store-purpose phrase with the self-spec category (#87)`

## 2. Verification and completion

- [x] 2.1 Run the validation gate — `openspec validate decide-self-spec-placement --type change` — and confirm `valid: true` (non-strict per ADR-0003; this change carries the two delta specs authored at the specs stage, and their fenced-Gherkin step warnings are the documented known issue)
- [x] 2.2 Run the strict docs build the way CI does — `uv sync --locked && uv run tools/docs_site.py build` — and confirm zero invalid links and zero invalid anchors over the edited pages and the staged ADR-0021
- [x] 2.3 Run the repo Mermaid lint over the corpus — `uv run tools/mermaid_lint.py` — and confirm zero findings (the design's diagram passed at the design stage; the corpus run guards the landing)
- [x] 2.4 Sweep the deliverables against issue #87's rules — no kit-owned path touched (diff against `KIT-MANIFEST.yaml`'s copy-list: no **kit version file** bump owed, the **kit reminder** stays green, the **kit release gate** does not engage at archive); no historical ADR edited (`adr/0001`–`0020` untouched; ADR-0021 and its companion are the only `adr/` additions); ADR-0001's two-channel model preserved — no mechanism change lands (no store-layout, spec-index, or `store.yaml` edit); the governance row keeps its parenthetical and decider; the intros' qualifier duplicates no existing sentence and leaves the launch sentence to #70; durable claims carry no spec counts and no issue numbers; every new sentence renders "HEP Metadex" per ADR-0017
- [x] 2.5 Commit any remaining work per conventional commits with the `(#87)` suffix, push the apply branch `87-apply-decide-self-spec-placement` (cut from `main` after the planning merge), open the implementation PR referencing issue #87, and present it — link, checks status, change summary — for explicit merge-time approval per the **Human review gate** (never merge on a task-list step's authority)
