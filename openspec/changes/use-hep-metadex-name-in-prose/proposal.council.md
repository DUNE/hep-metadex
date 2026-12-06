# Council Notes: proposal

## Author Summary

The proposal frames the change as brand-versus-identifier: prose across all non-archived markdown (50 of 166 slug-matching lines) reads "HEP Metadex", 93 identifier lines keep the slug byte-for-byte, and the 23 delegated judgment calls resolve as brand-versus-identity. It covers the site-chrome rename (`site_name`, header comment, `docs_site.py` docstring), the kit discipline for the kit-owned bootstrap command source (bump 1.2.1 → 1.2.2, "Fixed" changelog entry, release before archive), and spec deltas for the three touched capabilities (`docs-site`, `store-identity`, `bootstrap-command`). The kit bump size (patch, "Fixed") was settled with the user before drafting.

## Reviewer Challenges

- The "Files changed" bullet listed CONTRIBUTING.md — whose single slug match is a CLI flag value that keeps the slug — and used the survey's 28 matching-file count as the edited-file count.
- The judgment-calls bullet dropped the issue's fourth delegated resolution: comments inside fenced config examples lean rename, while identifier values embedded in a renamed comment keep the slug.
- The Modified Capabilities bullets left three slug-bearing spec lines without a stated disposition (store-identity's requirement body; bootstrap-command's prerequisites and doctor lines), risking renamed main-spec text with no delta or vice versa.
- "stage rules mirroring hep-metadex" was attributed to the greenfield scenario as well as the requirement body.
- The standalone `hep-metadex-bootstrap.md` release-asset republish (same filename, new checksum) was missing from Impact.
- Survey counts were hedged ("roughly") and phrased as occurrences rather than lines.
- The Why section's middle sentence ran ~60 words; the New Capabilities "None." carried its gloss in the same paragraph.
- Minor precision: the pyproject name was absent from the identifier keep list; "nothing runtime to break" overstated (repo-local Python exists and gates this very change); nothing foreclosed well-meant edits to historical CHANGELOG entries.

## Resolutions

- Accepted: Files-edited bullet rewritten to the verified 22-file set (28 matching minus the six identifier-only files: CONTRIBUTING.md, `docs/governance.md`, `adr/0012`, and the `experiment-references`, `adopter-onboarding`, `kit-releases` specs); CHANGELOG's edits named as header sentence plus the new [1.2.2] entry; "this change's own artifacts" dropped from the list.
- Accepted: the config-example comment rule added with the `docs/setup.md` example and the embedded-flag keep.
- Accepted with adjudication: store-identity's *OpenSpec Store identity metadata* requirement body renames — the issue lists "the hep-metadex store/repository" as prose and requirement bodies are narrative — so that capability's delta covers the Purpose line plus that requirement; bootstrap-command's *Prerequisites check* and *Doctor to green* lines keep the slug as machine-identity contexts naming the registration/reference by id; every disposition is now stated in the capability bullets.
- Accepted: string-to-location attribution corrected; the asset-republish clause added; counts stated exactly as line counts (166 = 50 + 23 + 93) with the mixed-line note; the Why sentence split; "None." set on its own line.
- Accepted: pyproject name added to the keep list; "nothing runtime to break" replaced with "no runtime code paths change"; the CHANGELOG historical-entry foreclosure added.

## Remaining Risks

- The 22/28 file split and the 50/23/93 line counts derive from the issue's 2026-12-04 survey plus this change's own grep; a line shifted during apply moves a count by one — the tasks stage should verify counts mechanically rather than trust them.
- The identity-context keep rule now spans Given/Then steps and two requirement-body phrases ("OpenSpec Store registration", "reference as ok"); a future contributor may read that asymmetry as inconsistency — the design stage records the rule as: names the machine artifact by id → keep; names the project/repository as a thing → rename.
- The issue's own table says "7 files" for `docs/` where the grep finds 6 (its 60-line count holds); the proposal states the grep-verified 28.
