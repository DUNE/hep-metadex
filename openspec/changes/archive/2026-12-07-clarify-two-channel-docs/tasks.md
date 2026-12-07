> Verification approach for this change (design D4; issue #72 out of scope):
> this change declares `skip_specs`, so no delta scenarios exist, and the
> repository is a zero-runtime specification repository with no bootable
> application for an acceptance runner — acceptance-suite scaffolding stays
> deferred (the #20 precedent, ADR-0006). Verification is the strict docs
> build (`uv run tools/docs_site.py build` — staging plus `zensical build
> --strict`), the validation gate (`valid: true`, non-strict per ADR-0003),
> and the deliverables sweep in group 5. BDD zone rules: the six target files
> are code zone (outside `openspec/`), each edit landing its own conventional
> commit with the `(#72)` suffix; planning artifacts are specs zone;
> `tasks.md` is zone-neutral.

## 1. Glossary terminology pass (code zone)

- [x] 1.1 Add the **self-spec** term to `glossary/technical.md` beside the **spec index** row (design D3) — one-sentence definition (a published spec describing the HEP Metadex store's own machinery rather than a capability shared with experiments), Use When (referring to the specs the store publishes about itself, which ride the spec index like any other store spec), Avoid (confusing with **common capability** specs — behavior shared across experiments that experiment repositories cite and specialize — or implying self-specs are experiment-facing requirements); commit as `docs(glossary): define the self-spec term (#72)`
- [x] 1.2 Redefine the **spec index** row in `glossary/technical.md` — "The list of an OpenSpec Store's specs — one-line summaries plus fetch commands — injected into the artifact workflows of connected repositories" — dropping "common capability" per the verified Stores behavior, with the HEP Metadex index carrying its self-specs alongside common capability specs as they land; adjust Use When/Avoid to match; commit as `docs(glossary): correct the spec index definition to the stores behavior (#72)`
- [x] 1.3 Redefine the **workflow scaffolding** row's Use When column — "Referring to what flows by versioned kit release rather than through the OpenSpec Store" (design D1); commit as `docs(glossary): name channel 2 by its release mechanism (#72)`

## 2. Landing page and canonical channel-2 name (code zone)

- [x] 2.1 Rewrite the `docs/index.md` "What flows where" channel-2 item to the ADR-0009 mechanism — "**Workflow scaffolding** replicates by versioned **kit release**. The kit is installed from a semantically versioned, checksum-verified GitHub release at bootstrap time; it never flows through the store." — matching the README's channel-2 wording, and align the page's intro phrase ("that experiments install by template" → the versioned-release phrasing); commit as `docs(site): teach the versioned kit release mechanism on the landing page (#72)`
- [x] 2.2 Align the README.md intro — "(schema, skills, commands, subagents) that experiments install by template" names the versioned kit release instead (design D1); commit as `docs(readme): name channel 2 by its release mechanism in the intro (#72)`
- [x] 2.3 Align the `docs/hsf-affiliation.md` applicability bullet — "workflow scaffolding installed by template" becomes "installed from a versioned kit release"; commit as `docs(governance): align the applicability bullet's channel-2 name (#72)`

## 3. Reconciliation and content routing (code zone)

- [x] 3.1 Reframe the README.md launch claim ("The store currently launches with no common capability specs by design — the first is the immediate follow-up change — so early adopters connect to the workflow and grow with the store's first specs.") to state the self-spec distinction: the store publishes self-specs today while no common capability spec has landed yet — no counts, no issue numbers (design D5), prose rendering "HEP Metadex" per ADR-0017; commit as `docs(readme): reconcile the launch claim with the self-spec distinction (#72)`
- [x] 3.2 Fix the three conflated rows of the `docs/setup.md` store-layout table — `openspec/specs/` (the store's published specifications: its self-specs today, common capability specs as they land), `openspec/changes/` (in-flight store changes, self-spec and common-spec alike; the archive holds completed ones), and the `.agents/`, `.opencode/`, `AGENTS.md`, `docs/` row (workflow scaffolding and the kit-shipped parts of `docs/` ride the kit release channel; the rest of `docs/` is repo-local); commit as `docs(setup): state the self-spec distinction in the store layout (#72)`
- [x] 3.3 Add the adopter-facing content-routing paragraph to `docs/setup.md`'s two-channels section, after the write-back note — common capability content rides the store via **write-back**, workflow machinery rides ADR-0008's kit layers, repo-local material rides neither — pointing to CONTRIBUTING.md (design D2); commit as `docs(setup): add the adopter-facing content-routing paragraph (#72)`
- [x] 3.4 Add the channel-split passage to CONTRIBUTING.md's "Where Decisions Live", extending the section with the same routing rule (design D2) while keeping the existing ADR-0008 reference intact (the `governance-docs` requirement); commit as `docs(contributing): add the content-routing rule to where decisions live (#72)`

## 4. Follow-up issue

- [x] 4.1 File the follow-up issue with the intent-material template (per the Writing Issues section of `docs/intent-prompt-guidelines.md` and the change form): whether self-specs belong in the store's published specs directory (the mechanism question, flagged to decide before the first common capability joins the unfiltered spec index), plus the published-wording residuals it owns — the `bootstrap-command` spec's "template install" phrasing, the `experiment-references` spec's "each common capability" index framing, and the `governance.md` Decision Rights parenthetical — citing issue #72 as provenance (design D6)

## 5. Verification and completion

- [x] 5.1 Run the strict docs build the way CI does — `uv sync --locked && uv run tools/docs_site.py build` — and confirm the staged strict build succeeds with zero invalid links and zero invalid anchors
- [x] 5.2 Run `openspec validate clarify-two-channel-docs --type change` and confirm `valid: true` (non-strict per ADR-0003; this change declares `skip_specs`, so no delta scenarios exist)
- [x] 5.3 Sweep the deliverables against issue #72's rules: no kit-owned path touched (diff against `KIT-MANIFEST.yaml`'s paths — no **kit version file** bump is owed and the **Kit reminder** stays green); no ADR record edited; no capability spec edited; docs keep their relative, **org-neutral** links; the spec-required doc paths (`docs/setup.md`, `docs/usage.md`, `docs/governance.md`, `docs/hsf-affiliation.md`) stay in place; every new or redefined glossary term carries Use When/Avoid; the new prose renders "HEP Metadex" per ADR-0017; "Where Decisions Live" still references ADR-0008; the hsf-affiliation checklist still maps every required guideline; the reframed claims carry no spec counts and no issue numbers; "template" in live prose names only the upstream intent-driven template
- [x] 5.4 Commit any remaining work per conventional commits with the `(#72)` suffix, push the apply branch `72-apply-clarify-two-channel-docs` (cut from `main` after the planning merge), open the implementation PR referencing issue #72, and present it — link, checks status, change summary — for explicit merge-time approval per the **Human review gate** (never merge on a task-list step's authority)
