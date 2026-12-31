"""Unit tests for tools/docs_site.py — stdlib unittest only.

Run from the repository root:

    uv run python -m unittest discover -s tools -p "*_test.py"
"""

import copy
import importlib.util
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

# tools/ is not a package; load the module under test by file path so
# `python -m unittest discover -s tools` works without __init__.py.
_MODULE_PATH = Path(__file__).resolve().parent / "docs_site.py"
_SPEC = importlib.util.spec_from_file_location("docs_site", _MODULE_PATH)
docs_site = importlib.util.module_from_spec(_SPEC)
sys.modules["docs_site"] = docs_site
_SPEC.loader.exec_module(docs_site)

REPO_URL = "https://github.com/DUNE/hep-metadex"


def _write_files(root: Path, files: dict[str, str]) -> None:
    """Write a fake tree under ``root``: relative path -> file text."""
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _reference_roots(repo_root: Path) -> dict[str, Path]:
    """The four-root source mapping main() wires from REPO_ROOT."""
    return {
        "glossary": repo_root / "glossary",
        "adr": repo_root / "adr",
        "openspec/specs": repo_root / "openspec" / "specs",
        "openspec/changes/archive": repo_root
        / "openspec"
        / "changes"
        / "archive",
    }


# A realistic changelog page: the kit's release record, headed by its
# H1 — the title source for the Reference list's changelog entry.
_CHANGELOG_PAGE = (
    "# Changelog\n"
    "\n"
    "All notable changes to the kit are documented in this file.\n"
    "\n"
    "## [1.2.3] - 2026-12-24\n"
    "\n"
    "### Added\n"
    "- Stage the changelog in the documentation site (#116).\n"
)

# A realistic glossary page: the H1 over the kit-mandated four-column
# term table. The staging pass presentation-transforms every page
# staged from glossary/ and fails loudly on a table-less one (design
# D2), so every fake glossary page carries the table; the transform
# preserves the H1-first shape, so the nav-title rule keeps titling
# the staged page.
_GLOSSARY_PAGE = (
    "# Glossary: Domain Terms\n"
    "\n"
    "| Term | Definition | Use When | Avoid |\n"
    "| --- | --- | --- | --- |\n"
    "| Experiment repository | A code repository holding one "
    "experiment's domain-specific specs, changes, and implementation. "
    "| Referring to a consuming repository like **DUNE Metadex**. "
    "| Using for the HEP Metadex reference repository itself. |\n"
)

# The technical glossary's counterpart, one cell carrying the
# geometry-preserving ../adr/ link the real term cells carry: staged
# under reference/glossary/, the link already resolves to the staged
# ADR page, so the two-tier rewrite passes it through unrewritten.
_GLOSSARY_TECHNICAL_PAGE = (
    "# Glossary: Technical Terms\n"
    "\n"
    "| Term | Definition | Use When | Avoid |\n"
    "| --- | --- | --- | --- |\n"
    "| Two-tier link rewrite | The [ADR-0005]"
    "(../adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md) "
    "rule resolving a staged page's relative links in two tiers. "
    "| Describing how a staged page's links resolve. "
    "| Rewriting absolute URLs. |\n"
)


class RewriteOutOfTreeLinksTest(unittest.TestCase):
    def test_resolves_glossary_link_to_the_staged_reference_page(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "See the [domain glossary](../glossary/domain.md) for terms.", REPO_URL
        )
        self.assertEqual(
            rewritten,
            "See the [domain glossary](reference/glossary/domain.md) for terms.",
        )

    def test_resolves_adr_link_to_the_staged_reference_page(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "See [ADR-0007](../adr/0007-publish-zensical-docs-site-on-github-pages.md).",
            REPO_URL,
        )
        self.assertEqual(
            rewritten,
            "See [ADR-0007]"
            "(reference/adr/0007-publish-zensical-docs-site-on-github-pages.md).",
        )

    def test_resolves_spec_link_to_the_staged_reference_page(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "The [docs-site spec](../openspec/specs/docs-site/spec.md) governs this.",
            REPO_URL,
        )
        self.assertEqual(
            rewritten,
            "The [docs-site spec]"
            "(reference/openspec/specs/docs-site/spec.md) governs this.",
        )

    def test_resolves_archive_link_to_the_staged_reference_page(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "See the [theme proposal]"
            "(../openspec/changes/archive/2026-11-20-modernize-docs-site-theme/proposal.md).",
            REPO_URL,
        )
        self.assertEqual(
            rewritten,
            "See the [theme proposal](reference/openspec/changes/archive/"
            "2026-11-20-modernize-docs-site-theme/proposal.md).",
        )

    def test_preserves_fragment_on_staged_reference_links(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "Check [ADR-0007's status]"
            "(../adr/0007-publish-zensical-docs-site-on-github-pages.md#status).",
            REPO_URL,
        )
        self.assertEqual(
            rewritten,
            "Check [ADR-0007's status]"
            "(reference/adr/0007-publish-zensical-docs-site-on-github-pages.md#status).",
        )

    def test_preserves_anchor_fragment_on_rewritten_link(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "Try the [README quick start](../README.md#quick-start).", REPO_URL
        )
        self.assertEqual(
            rewritten,
            "Try the [README quick start]"
            "(https://github.com/DUNE/hep-metadex/blob/main/README.md#quick-start).",
        )

    def test_keeps_leading_dot_of_dotfile_targets(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "CI runs [validate.yml](../.github/workflows/validate.yml).", REPO_URL
        )
        self.assertEqual(
            rewritten,
            "CI runs [validate.yml]"
            "(https://github.com/DUNE/hep-metadex/blob/main/.github/workflows/validate.yml).",
        )

    def test_keeps_non_archive_openspec_paths_on_the_github_tier(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "The [config](../openspec/config.yaml) gates every change.", REPO_URL
        )
        self.assertEqual(
            rewritten,
            "The [config](https://github.com/DUNE/hep-metadex/blob/main/"
            "openspec/config.yaml) gates every change.",
        )

    def test_keeps_active_change_links_on_the_github_tier(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "This [change's design]"
            "(../openspec/changes/publish-reference-content-in-site/design.md)"
            " is still active.",
            REPO_URL,
        )
        self.assertEqual(
            rewritten,
            "This [change's design](https://github.com/DUNE/hep-metadex/blob/main/"
            "openspec/changes/publish-reference-content-in-site/design.md)"
            " is still active.",
        )

    def test_rewrites_every_link_on_a_line_with_several(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "The [spec index](../glossary/technical.md) and "
            "[ADR-0003](../adr/0003-fenced-gherkin-single-source-validation-gate.md) both apply.",
            REPO_URL,
        )
        self.assertEqual(
            rewritten,
            "The [spec index](reference/glossary/technical.md) and "
            "[ADR-0003]"
            "(reference/adr/0003-fenced-gherkin-single-source-validation-gate.md)"
            " both apply.",
        )

    def test_resolves_multi_parent_prefixes_to_the_staged_reference_page(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "See [ADR-0001](../../adr/0001-serve-experiments-via-readonly-store-references.md).",
            REPO_URL,
        )
        self.assertEqual(
            rewritten,
            "See [ADR-0001]"
            "(reference/adr/0001-serve-experiments-via-readonly-store-references.md).",
        )

    def test_leaves_in_tree_relative_links_untouched(self):
        text = "Continue with [setup](setup.md), [usage](usage.md#anchor), or [top](#section)."
        rewritten, count = docs_site.rewrite_out_of_tree_links(text, REPO_URL)
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_leaves_absolute_urls_untouched(self):
        text = (
            "The site lives at [dune.github.io](https://dune.github.io/hep-metadex/) — "
            "see [the repo](https://github.com/DUNE/hep-metadex)."
        )
        rewritten, count = docs_site.rewrite_out_of_tree_links(text, REPO_URL)
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_uses_repo_url_ending_in_slash_without_doubling_it(self):
        rewritten, _ = docs_site.rewrite_out_of_tree_links(
            "See the [README](../README.md).",
            "https://github.com/DUNE/hep-metadex/",
        )
        self.assertEqual(
            rewritten,
            "See the [README](https://github.com/DUNE/hep-metadex/blob/main/README.md).",
        )

    def test_leaves_links_inside_fenced_code_blocks_untouched(self):
        text = (
            "Before [link](../glossary/domain.md)\n"
            "```text\n"
            "cd ../glossary or see [sample](../glossary/domain.md)\n"
            "```\n"
            "After [link](../glossary/domain.md)\n"
        )
        rewritten, count = docs_site.rewrite_out_of_tree_links(text, REPO_URL)
        self.assertIn("cd ../glossary or see [sample](../glossary/domain.md)", rewritten)
        self.assertEqual(count, 2)

    def test_reports_the_number_of_links_rewritten(self):
        text = (
            "[a](../glossary/technical.md)\n"
            "[b](../glossary/domain.md) and [c](../README.md#quick-start)\n"
        )
        _, count = docs_site.rewrite_out_of_tree_links(text, REPO_URL)
        self.assertEqual(count, 3)


class RewritePageLinksTest(unittest.TestCase):
    """Two-tier resolution for staged reference pages.

    Staged reference pages mirror repository paths under ``reference/``,
    so a link whose relative target resolves inside that subtree already
    reaches the right staged page and passes through untouched, while a
    link that escapes it resolves by the same two-tier rule as a docs
    page's links (design D3).
    """

    def test_resolves_escaping_readme_link_to_the_github_tier(self):
        rewritten, count = docs_site.rewrite_page_links(
            "Start with the [README](../../README.md).",
            REPO_URL,
            "adr/0007-publish-zensical-docs-site-on-github-pages.md",
        )
        self.assertEqual(
            rewritten,
            "Start with the [README]"
            "(https://github.com/DUNE/hep-metadex/blob/main/README.md).",
        )
        self.assertEqual(count, 1)

    def test_resolves_escaping_docs_link_to_the_staged_docs_page(self):
        rewritten, _ = docs_site.rewrite_page_links(
            "See [setup](../docs/setup.md).",
            REPO_URL,
            "adr/0007-publish-zensical-docs-site-on-github-pages.md",
        )
        self.assertEqual(rewritten, "See [setup](../../setup.md).")

    def test_resolves_escaping_in_site_link_to_the_staged_reference_page(self):
        rewritten, _ = docs_site.rewrite_page_links(
            "See the [domain glossary](../../glossary/domain.md).",
            REPO_URL,
            "adr/0007-publish-zensical-docs-site-on-github-pages.md",
        )
        self.assertEqual(
            rewritten, "See the [domain glossary](../glossary/domain.md)."
        )

    def test_resolves_escaping_contributing_links_to_the_staged_page(self):
        rewritten, count = docs_site.rewrite_page_links(
            "See [CONTRIBUTING.md](../CONTRIBUTING.md) for the policy.",
            REPO_URL,
            "docs/index.md",
        )
        self.assertEqual(
            rewritten,
            "See [CONTRIBUTING.md](reference/CONTRIBUTING.md) for the policy.",
        )
        self.assertEqual(count, 1)

    def test_preserves_fragments_on_contributing_link_flips(self):
        rewritten, _ = docs_site.rewrite_page_links(
            "Start with [the pull-request rules](../CONTRIBUTING.md#pull-requests).",
            REPO_URL,
            "docs/index.md",
        )
        self.assertEqual(
            rewritten,
            "Start with [the pull-request rules]"
            "(reference/CONTRIBUTING.md#pull-requests).",
        )

    def test_resolves_escaping_changelog_links_to_the_staged_page(self):
        rewritten, count = docs_site.rewrite_page_links(
            "Each release's body is its [changelog](../CHANGELOG.md) section.",
            REPO_URL,
            "docs/usage.md",
        )
        self.assertEqual(
            rewritten,
            "Each release's body is its [changelog]"
            "(reference/CHANGELOG.md) section.",
        )
        self.assertEqual(count, 1)

    def test_keeps_look_alike_paths_on_the_github_tier(self):
        rewritten, count = docs_site.rewrite_page_links(
            "The [backup](../CONTRIBUTING.md.bak) is not a staged page.",
            REPO_URL,
            "docs/index.md",
        )
        self.assertEqual(
            rewritten,
            "The [backup]"
            "(https://github.com/DUNE/hep-metadex/blob/main/CONTRIBUTING.md.bak)"
            " is not a staged page.",
        )
        self.assertEqual(count, 1)

    def test_keeps_changelog_look_alike_paths_on_the_github_tier(self):
        rewritten, count = docs_site.rewrite_page_links(
            "The [backup](../CHANGELOG.md.bak) is not a staged page.",
            REPO_URL,
            "docs/usage.md",
        )
        self.assertEqual(
            rewritten,
            "The [backup]"
            "(https://github.com/DUNE/hep-metadex/blob/main/CHANGELOG.md.bak)"
            " is not a staged page.",
        )
        self.assertEqual(count, 1)

    def test_passes_geometry_preserving_links_through_unrewritten(self):
        text = (
            "ADR-0005 [distributes the gate]"
            "(../adr/0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md).\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "glossary/technical.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_passes_in_tree_docs_links_through_unrewritten(self):
        text = (
            "**Adopting an experiment** — [setup.md](setup.md) walks a fresh "
            "repository to a connected one; [harnesses/opencode.md]"
            "(harnesses/opencode.md) covers the agent harness.\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "docs/index.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_leaves_fenced_links_untouched_on_staged_pages(self):
        text = (
            "```text\n"
            "see [the README](../../README.md)\n"
            "```\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "glossary/technical.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)


class RewriteRootFilePageLinksTest(unittest.TestCase):
    """Root-relative links from a staged repository-root file's page.

    A repository-root file such as CONTRIBUTING.md stages at
    ``reference/CONTRIBUTING.md``, so its links to repository paths carry
    no ``../`` prefix and must still resolve by the two-tier rule: in-site
    and ``docs/`` targets map to staged pages — passing through
    byte-identical when the staged geometry already resolves them — while
    everything else, including trailing-slash directory targets, lands on
    the GitHub tier. Non-relative targets (scheme-absolute URLs,
    ``mailto:``, pure ``#fragment`` links, root-absolute site paths) and
    fenced example links stay untouched.
    """

    def test_passes_root_relative_glossary_links_through_unrewritten(self):
        text = (
            "This policy is deliberately [org-agnostic](glossary/domain.md): "
            "it names no organization-specific process.\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_passes_root_relative_adr_file_links_through_unrewritten(self):
        text = (
            "Spec-validation CI gates on `valid: true` ([ADR-0003]"
            "(adr/0003-fenced-gherkin-single-source-validation-gate.md)).\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_rewrites_root_relative_docs_links_to_the_staged_docs_page(self):
        rewritten, count = docs_site.rewrite_page_links(
            "The documented pattern lives in [docs/usage.md](docs/usage.md).",
            REPO_URL,
            "CONTRIBUTING.md",
        )
        self.assertEqual(
            rewritten,
            "The documented pattern lives in [docs/usage.md](../usage.md).",
        )
        self.assertEqual(count, 1)

    def test_preserves_fragments_on_root_relative_docs_rewrites(self):
        rewritten, _ = docs_site.rewrite_page_links(
            "Keep the [change lifecycle](docs/usage.md#the-change-lifecycle) in order.",
            REPO_URL,
            "CONTRIBUTING.md",
        )
        self.assertEqual(
            rewritten,
            "Keep the [change lifecycle](../usage.md#the-change-lifecycle) in order.",
        )

    def test_rewrites_root_relative_dot_github_links_to_the_github_tier(self):
        rewritten, count = docs_site.rewrite_page_links(
            "New issues open through the [change form]"
            "(.github/ISSUE_TEMPLATE/change.yml).",
            REPO_URL,
            "CONTRIBUTING.md",
        )
        self.assertEqual(
            rewritten,
            "New issues open through the [change form]"
            "(https://github.com/DUNE/hep-metadex/blob/main/"
            ".github/ISSUE_TEMPLATE/change.yml).",
        )
        self.assertEqual(count, 1)

    def test_rewrites_root_relative_dot_agents_links_to_the_github_tier(self):
        rewritten, count = docs_site.rewrite_page_links(
            "The [glossary skill](.agents/skills/glossary/SKILL.md) enforces "
            "this in review.",
            REPO_URL,
            "CONTRIBUTING.md",
        )
        self.assertEqual(
            rewritten,
            "The [glossary skill]"
            "(https://github.com/DUNE/hep-metadex/blob/main/"
            ".agents/skills/glossary/SKILL.md) enforces this in review.",
        )
        self.assertEqual(count, 1)

    def test_rewrites_trailing_slash_directory_targets_to_the_github_tier(self):
        rewritten, count = docs_site.rewrite_page_links(
            "Decision records live as ADRs in [adr/](adr/).",
            REPO_URL,
            "CONTRIBUTING.md",
        )
        self.assertEqual(
            rewritten,
            "Decision records live as ADRs in [adr/]"
            "(https://github.com/DUNE/hep-metadex/blob/main/adr/).",
        )
        self.assertEqual(count, 1)

    def test_resolves_escaping_readme_links_from_the_repo_root(self):
        rewritten, count = docs_site.rewrite_page_links(
            "The [repository root](../README.md) stays the adopter entry point.",
            REPO_URL,
            "CONTRIBUTING.md",
        )
        self.assertEqual(
            rewritten,
            "The [repository root]"
            "(https://github.com/DUNE/hep-metadex/blob/main/README.md)"
            " stays the adopter entry point.",
        )
        self.assertEqual(count, 1)

    def test_rewrites_only_the_links_that_need_it_on_a_contributing_page(self):
        text = (
            "This policy is [org-agnostic](glossary/domain.md): issues open "
            "through the [change form](.github/ISSUE_TEMPLATE/change.yml), "
            "the [change lifecycle](docs/usage.md#the-change-lifecycle) "
            "governs the work, and decision records live in [adr/](adr/).\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(
            rewritten,
            "This policy is [org-agnostic](glossary/domain.md): issues open "
            "through the [change form](https://github.com/DUNE/hep-metadex/"
            "blob/main/.github/ISSUE_TEMPLATE/change.yml), the "
            "[change lifecycle](../usage.md#the-change-lifecycle) governs "
            "the work, and decision records live in [adr/]"
            "(https://github.com/DUNE/hep-metadex/blob/main/adr/).\n",
        )
        self.assertEqual(count, 3)

    def test_leaves_fenced_example_links_untouched(self):
        text = (
            "```text\n"
            "See [usage](docs/usage.md), the [change form]"
            "(.github/ISSUE_TEMPLATE/change.yml), and [adr/](adr/).\n"
            "```\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_leaves_scheme_absolute_urls_untouched(self):
        text = "The [repository](https://github.com/DUNE/hep-metadex) hosts everything."
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_leaves_mailto_links_untouched(self):
        text = "Write the [maintainers](mailto:metadex-maintainers@example.org) first."
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_leaves_pure_fragment_links_untouched(self):
        text = (
            "Jump back to [top](#section) or the "
            "[glossary discipline](#glossary-discipline) for terminology.\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)

    def test_leaves_root_absolute_paths_untouched(self):
        text = (
            "The [site glossary](/reference/glossary/domain.md) is reachable "
            "from the site root.\n"
        )
        rewritten, count = docs_site.rewrite_page_links(
            text, REPO_URL, "CONTRIBUTING.md"
        )
        self.assertEqual(rewritten, text)
        self.assertEqual(count, 0)


class GlossaryTransformTest(unittest.TestCase):
    """The glossary presentation transform: parse, sort, emit (design D2/D3/D5).

    transform_glossary_page is a pure function over a glossary page's
    Markdown text: it locates the four-column term table — the
    ``| Term | Definition | Use When | Avoid |`` header row, its
    separator row, and the data rows that follow — and replaces that
    table span with one H2 term block per data row, sorted
    alphabetically by the normalized sort key (the term cell stripped,
    casefolded, hyphens mapped to spaces, internal whitespace collapsed
    to single spaces, then a plain code-point comparison). Every line
    outside the table span passes through verbatim, so the H1 stays the
    page's first line. Each block carries the term cell verbatim as its
    heading and the three content cells verbatim in a two-column
    Field/Content mini-table.

    The same function fails loudly — DocsSiteError, never a silent
    guess, never a partial page (design D2/D4): a data row splitting
    to any cell count other than four (a raw pipe inside a cell reads
    as a fifth cell), a glossary page carrying no four-column table at
    all, and two terms on one page sharing a normalized key each abort
    with a message naming the offender. The duplicate check is per
    page — the function only ever sees one page's text, so the same
    term on another glossary page is not this page's duplicate.
    """

    def _page(self, data_rows: list[str]) -> str:
        """A glossary page whose table carries the given raw data-row lines."""
        return (
            "# Glossary: Technical Terms\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            + "".join(f"{row}\n" for row in data_rows)
        )

    def _emitted_terms(self, transformed: str) -> list[str]:
        """The emitted H2 term headings, in their emitted order."""
        return [
            line[3:] for line in transformed.splitlines() if line.startswith("## ")
        ]

    def test_replaces_the_table_with_one_h2_block_per_term(self):
        experiment_definition = (
            "A code repository holding one experiment's domain-specific "
            "specs, changes, and implementation; the staging pass "
            "([ADR-0014]"
            "(../adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md)) "
            "never edits it."
        )
        experiment_use_when = (
            "Referring to a consuming repository like **DUNE Metadex**."
        )
        experiment_avoid = "Using for the HEP Metadex reference repository itself."
        write_back_definition = (
            "An experiment proposing an improvement to a common capability "
            "spec into the OpenSpec Store via `--store hep-metadex`, from "
            "any directory."
        )
        write_back_use_when = "Describing the flow where common capabilities evolve."
        write_back_avoid = (
            "Using for an experiment's own local changes, which never "
            "leave its repository."
        )
        page = (
            "# Glossary: Domain Terms\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            f"| Experiment repository | {experiment_definition} | "
            f"{experiment_use_when} | {experiment_avoid} |\n"
            f"| Write-back | {write_back_definition} | "
            f"{write_back_use_when} | {write_back_avoid} |\n"
        )
        self.assertEqual(
            docs_site.transform_glossary_page(page),
            "# Glossary: Domain Terms\n"
            "\n"
            "## Experiment repository\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            f"| Definition | {experiment_definition} |\n"
            f"| Use When | {experiment_use_when} |\n"
            f"| Avoid | {experiment_avoid} |\n"
            "\n"
            "## Write-back\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            f"| Definition | {write_back_definition} |\n"
            f"| Use When | {write_back_use_when} |\n"
            f"| Avoid | {write_back_avoid} |\n",
        )

    def test_sorts_scrambled_rows_into_alphabetical_order(self):
        page = self._page([
            "| Workflow scaffolding | The adopter-copied CI and agent-harness files. "
            "| Referring to the versioned kit output. "
            "| Confusing with repository-local tooling. |",
            "| HSF affiliation | Endorsement by the HEP Software Foundation. "
            "| Referring to the legitimacy trigger. "
            "| Confusing with HSF GitHub hosting. |",
            "| Kit release gate | The check that blocks a release on an open change. "
            "| Describing the release-blocking rule. "
            "| Confusing with the release itself. |",
        ])
        self.assertEqual(
            self._emitted_terms(docs_site.transform_glossary_page(page)),
            ["HSF affiliation", "Kit release gate", "Workflow scaffolding"],
        )

    def test_sorts_a_term_before_its_own_prefix_extension(self):
        page = self._page([
            "| Kit release gate | The check that blocks a release on an open change. "
            "| Describing the release-blocking rule. "
            "| Confusing with the release itself. |",
            "| Kit release | A versioned bundle of the kit's owned paths. "
            "| Referring to a published kit version. "
            "| Confusing with a repository tag. |",
        ])
        self.assertEqual(
            self._emitted_terms(docs_site.transform_glossary_page(page)),
            ["Kit release", "Kit release gate"],
        )

    def test_sorts_terms_case_insensitively(self):
        page = self._page([
            "| Zebra | A term late in the alphabet. "
            "| Building the sort-key fixture. "
            "| Reading the fixture terms as real entries. |",
            "| Banana | A term from the middle of the alphabet. "
            "| Building the sort-key fixture. "
            "| Reading the fixture terms as real entries. |",
            "| apple | A term that starts lowercase. "
            "| Building the sort-key fixture. "
            "| Reading the fixture terms as real entries. |",
        ])
        self.assertEqual(
            self._emitted_terms(docs_site.transform_glossary_page(page)),
            ["apple", "Banana", "Zebra"],
        )

    def test_sorts_write_back_before_write_off(self):
        page = self._page([
            "| Write off | Dropping a shared term locally instead of proposing it back. "
            "| Describing a purely local deletion. "
            "| Using for the write-back flow. |",
            "| Write-back | An experiment proposing an improvement to a common "
            "capability spec. | Describing how shared specs evolve. "
            "| Using for an experiment's own local changes. |",
        ])
        self.assertEqual(
            self._emitted_terms(docs_site.transform_glossary_page(page)),
            ["Write-back", "Write off"],
        )

    def test_sorts_org_chart_before_org_neutral(self):
        page = self._page([
            "| Org-neutral | Naming no specific GitHub organization. "
            "| Describing org-independent identifiers. "
            "| Implying the hosting itself is neutral. |",
            "| Org chart | The reporting structure of a hosting organization. "
            "| Referring to who owns a repository. "
            "| Using for the store's governance. |",
        ])
        self.assertEqual(
            self._emitted_terms(docs_site.transform_glossary_page(page)),
            ["Org chart", "Org-neutral"],
        )

    def test_passes_non_table_lines_through_verbatim(self):
        page = (
            "# Glossary: Domain Terms\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            "| Kit release | A versioned bundle of the kit's owned paths. "
            "| Referring to a published kit version. "
            "| Confusing with a repository tag. |\n"
            "\n"
            "Every term above follows the glossary skill's mandated table format.\n"
        )
        self.assertEqual(
            docs_site.transform_glossary_page(page),
            "# Glossary: Domain Terms\n"
            "\n"
            "## Kit release\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            "| Definition | A versioned bundle of the kit's owned paths. |\n"
            "| Use When | Referring to a published kit version. |\n"
            "| Avoid | Confusing with a repository tag. |\n"
            "\n"
            "Every term above follows the glossary skill's mandated table format.\n",
        )

    def test_preserves_a_cells_relative_link_in_its_pre_rewrite_shape(self):
        definition = (
            "The [ADR-0014]"
            "(../adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md) "
            "rule resolving a staged page's relative links in two tiers."
        )
        page = (
            "# Glossary: Technical Terms\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            f"| Two-tier link rewrite | {definition} | "
            "Describing how a staged page's links resolve. | "
            "Rewriting absolute URLs. |\n"
        )
        transformed = docs_site.transform_glossary_page(page)
        self.assertIn(f"| Definition | {definition} |", transformed)

    def test_fails_loudly_on_a_data_row_with_too_few_cells(self):
        # The second row lost its Avoid cell, leaving three cells.
        page = self._page([
            "| HSF affiliation | Endorsement by the HEP Software Foundation. "
            "| Referring to the legitimacy trigger. "
            "| Confusing with HSF GitHub hosting. |",
            "| Kit release | A versioned bundle of the kit's owned paths. "
            "| Referring to a published kit version. |",
        ])
        with self.assertRaises(docs_site.DocsSiteError) as caught:
            docs_site.transform_glossary_page(page)
        self.assertIn(
            "A versioned bundle of the kit's owned paths.",
            str(caught.exception),
        )

    def test_fails_loudly_on_a_data_row_with_too_many_cells(self):
        # A raw pipe inside a cell reads as a fifth cell: the second
        # row's Avoid cell carries one.
        page = self._page([
            "| HSF affiliation | Endorsement by the HEP Software Foundation. "
            "| Referring to the legitimacy trigger. "
            "| Confusing with HSF GitHub hosting. |",
            "| Kit release gate | The check that blocks a release on an open change. "
            "| Describing the release-blocking rule. "
            "| Confusing with the release | the gate itself. |",
        ])
        with self.assertRaises(docs_site.DocsSiteError) as caught:
            docs_site.transform_glossary_page(page)
        self.assertIn(
            "The check that blocks a release on an open change.",
            str(caught.exception),
        )

    def test_fails_loudly_when_the_page_carries_no_term_table(self):
        # The kit's glossary skill mandates the four-column table, so
        # a glossary page without one is a format violation.
        page = (
            "# Glossary: Domain Terms\n"
            "\n"
            "Adopting an experiment means adopting its vocabulary. The "
            "terms below describe what a consuming repository owns and "
            "what the kit owns on its behalf.\n"
        )
        with self.assertRaises(docs_site.DocsSiteError) as caught:
            docs_site.transform_glossary_page(page)
        self.assertIn("table", str(caught.exception))

    def test_fails_loudly_on_two_terms_sharing_a_normalized_key(self):
        # "Self spec" and "Self-spec" strip, casefold, and hyphen-map
        # to one key, so emitting both would silently share an anchor.
        page = self._page([
            "| Self-spec | An experiment's own OpenSpec specification tree. "
            "| Referring to the experiment-local specs. "
            "| Using for the store's shared specs. |",
            "| Self spec | The local specification tree an experiment "
            "maintains for its own changes. "
            "| Describing experiment-local specifications. "
            "| Confusing with the store's shared specs. |",
        ])
        with self.assertRaises(docs_site.DocsSiteError) as caught:
            docs_site.transform_glossary_page(page)
        message = str(caught.exception)
        self.assertIn("Self spec", message)
        self.assertIn("Self-spec", message)

    def test_fails_loudly_on_the_same_term_listed_twice_on_one_page(self):
        # The plain duplicate the normalized key subsumes: two rows
        # carrying the identical term cell.
        page = self._page([
            "| Kit release | A versioned bundle of the kit's owned paths. "
            "| Referring to a published kit version. "
            "| Confusing with a repository tag. |",
            "| Kit release | The check that blocks a release on an open change. "
            "| Describing the release-blocking rule. "
            "| Confusing with the release itself. |",
        ])
        with self.assertRaises(docs_site.DocsSiteError) as caught:
            docs_site.transform_glossary_page(page)
        self.assertIn("Kit release", str(caught.exception))

    def test_duplicate_check_is_scoped_to_the_page_being_transformed(self):
        # Per-page scope (design D4): the other glossary page's table
        # could carry this same term and it would not be this page's
        # duplicate; the transform only ever receives one page's text,
        # and this page's own table has no duplicates, so it transforms.
        page = self._page([
            "| Write-back | An experiment proposing an improvement to a common "
            "capability spec into the OpenSpec Store via `--store hep-metadex`, "
            "from any directory. | Describing the flow where common "
            "capabilities evolve. | Using for an experiment's own local "
            "changes, which never leave its repository. |",
        ])
        self.assertEqual(
            self._emitted_terms(docs_site.transform_glossary_page(page)),
            ["Write-back"],
        )


class LoadConfigTest(unittest.TestCase):
    def test_returns_the_parsed_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "zensical.toml"
            config_path.write_text(
                "[project]\n"
                'site_name = "hep-metadex"\n'
                'repo_url = "https://github.com/DUNE/hep-metadex"\n'
                'docs_dir = "docs"\n',
                encoding="utf-8",
            )
            config = docs_site.load_config(config_path)
        self.assertEqual(config["project"]["site_name"], "hep-metadex")
        self.assertEqual(config["project"]["repo_url"], "https://github.com/DUNE/hep-metadex")
        self.assertEqual(config["project"]["docs_dir"], "docs")

    def test_fails_with_clear_message_when_config_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "zensical.toml"
            with self.assertRaises(docs_site.DocsSiteError) as raised:
                docs_site.load_config(config_path)
        self.assertIn("zensical.toml", str(raised.exception))

    def test_fails_with_clear_message_when_repo_url_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "zensical.toml"
            config_path.write_text(
                "[project]\n"
                'site_name = "hep-metadex"\n'
                'docs_dir = "docs"\n',
                encoding="utf-8",
            )
            with self.assertRaises(docs_site.DocsSiteError) as raised:
                docs_site.load_config(config_path)
        self.assertIn("repo_url", str(raised.exception))


class DeriveConfigTest(unittest.TestCase):
    def test_points_docs_dir_at_the_staging_tree(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
            }
        }
        derived = tomllib.loads(docs_site.derive_config_text(config))
        self.assertEqual(derived["project"]["docs_dir"], ".site-src")

    def test_passes_every_other_setting_through_unchanged(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "site_url": "https://dune.github.io/hep-metadex/",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "site_dir": "site",
                "strict": True,
            }
        }
        derived = tomllib.loads(docs_site.derive_config_text(config))
        expected = {
            "project": {
                "site_name": "hep-metadex",
                "site_url": "https://dune.github.io/hep-metadex/",
                "repo_url": REPO_URL,
                "docs_dir": ".site-src",
                "site_dir": "site",
                "strict": True,
            }
        }
        self.assertEqual(derived, expected)

    def test_round_trips_theme_table_and_sectioned_nav_unchanged(self):
        # The committed zensical.toml now carries a [project.theme] table and
        # a sectioned nav; both must survive derivation untouched.
        config = {
            "project": {
                "site_name": "hep-metadex",
                "site_url": "https://dune.github.io/hep-metadex/",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "site_dir": "site",
                "strict": True,
                "theme": {
                    "favicon": "https://avatars.githubusercontent.com/u/7131646?s=200&v=4",
                    "logo": "https://avatars.githubusercontent.com/u/7131646?s=200&v=4",
                    "features": [
                        "navigation.footer",
                        "navigation.instant",
                        "navigation.instant.prefetch",
                        "navigation.instant.preview",
                        "navigation.instant.progress",
                        "navigation.tracking",
                        "navigation.sections",
                        "navigation.path",
                        "navigation.expand",
                        "navigation.prune",
                        "toc.follow",
                        "navigation.top",
                    ],
                    "palette": [
                        {
                            "media": "(prefers-color-scheme)",
                            "toggle": {
                                "icon": "material/brightness-auto",
                                "name": "Switch to light mode",
                            },
                        },
                        {
                            "media": "(prefers-color-scheme: light)",
                            "scheme": "default",
                            "primary": "indigo",
                            "accent": "light-blue",
                            "toggle": {
                                "icon": "material/brightness-7",
                                "name": "Switch to dark mode",
                            },
                        },
                        {
                            "media": "(prefers-color-scheme: dark)",
                            "scheme": "slate",
                            "primary": "indigo",
                            "accent": "light-blue",
                            "toggle": {
                                "icon": "material/brightness-4",
                                "name": "Switch to light mode",
                            },
                        },
                    ],
                },
                "nav": [
                    {"Home": "index.md"},
                    {
                        "Getting Started": [
                            {"Setup": "setup.md"},
                            {"Usage": "usage.md"},
                        ]
                    },
                    {
                        "Governance": [
                            {"Governance": "governance.md"},
                            {"HSF Affiliation": "hsf-affiliation.md"},
                        ]
                    },
                    {
                        "Maintainers": [
                            {"Maintainer Guide": "maintainer.md"},
                            {"Intent Prompt Guidelines": "intent-prompt-guidelines.md"},
                        ]
                    },
                ],
            }
        }
        derived = tomllib.loads(docs_site.derive_config_text(config))
        expected = copy.deepcopy(config)
        expected["project"]["docs_dir"] = ".site-src"
        self.assertEqual(derived, expected)

    def test_emits_theme_as_a_nested_project_table(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "theme": {"name": "plin"},
            }
        }
        derived = tomllib.loads(docs_site.derive_config_text(config))
        self.assertEqual(derived["project"]["theme"], {"name": "plin"})

    def test_emits_nav_arrays_with_strings_and_inline_tables(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "nav": ["index.md", {"Setup": "setup.md"}, "usage.md"],
            }
        }
        derived = tomllib.loads(docs_site.derive_config_text(config))
        self.assertEqual(
            derived["project"]["nav"], ["index.md", {"Setup": "setup.md"}, "usage.md"]
        )

    def test_appends_the_reference_section_after_the_committed_nav(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "nav": [
                    {"Home": "index.md"},
                    {
                        "Getting Started": [
                            {"Setup": "setup.md"},
                            {"Usage": "usage.md"},
                        ]
                    },
                    {"Governance": [{"Governance": "governance.md"}]},
                    {"Maintainers": [{"Maintainer Guide": "maintainer.md"}]},
                ],
            }
        }
        committed = copy.deepcopy(config)
        reference_nav = {
            "Reference": [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                }
            ]
        }
        derived = tomllib.loads(docs_site.derive_config_text(config, [reference_nav]))
        self.assertEqual(
            derived["project"]["nav"], committed["project"]["nav"] + [reference_nav]
        )
        self.assertEqual(config, committed)

    def test_appends_every_generated_section_in_order_after_the_committed_nav(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "nav": [
                    {"Home": "index.md"},
                    {"Maintainers": [{"Maintainer Guide": "maintainer.md"}]},
                ],
            }
        }
        committed = copy.deepcopy(config)
        generated_nav = [
            {"Contributing": [{"Contributing": "reference/CONTRIBUTING.md"}]},
            {
                "Reference": [
                    {
                        "Glossary": [
                            {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                        ]
                    }
                ]
            },
        ]
        derived = tomllib.loads(docs_site.derive_config_text(config, generated_nav))
        self.assertEqual(
            derived["project"]["nav"], committed["project"]["nav"] + generated_nav
        )
        self.assertEqual(config, committed)

    def test_leaves_the_nav_untouched_when_no_reference_nav_is_derived(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "nav": [
                    {"Home": "index.md"},
                    {"Maintainers": [{"Maintainer Guide": "maintainer.md"}]},
                ],
            }
        }
        committed = copy.deepcopy(config["project"]["nav"])
        derived = tomllib.loads(docs_site.derive_config_text(config, None))
        self.assertEqual(derived["project"]["nav"], committed)

    def test_round_trips_the_reference_section_through_tomllib(self):
        config = {
            "project": {
                "site_name": "hep-metadex",
                "site_url": "https://dune.github.io/hep-metadex/",
                "repo_url": REPO_URL,
                "docs_dir": "docs",
                "site_dir": "site",
                "strict": True,
                "nav": [
                    {"Home": "index.md"},
                    {
                        "Getting Started": [
                            {"Setup": "setup.md"},
                            {"Usage": "usage.md"},
                        ]
                    },
                    {
                        "Governance": [
                            {"Governance": "governance.md"},
                            {"HSF Affiliation": "hsf-affiliation.md"},
                        ]
                    },
                    {
                        "Maintainers": [
                            {"Maintainer Guide": "maintainer.md"},
                            {"Intent Prompt Guidelines": "intent-prompt-guidelines.md"},
                        ]
                    },
                ],
            }
        }
        committed = copy.deepcopy(config)
        change = "2026-11-20-modernize-docs-site-theme"
        reference_nav = {
            "Reference": [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                },
                {
                    "ADRs": [
                        {
                            "ADR-0007: Publish the documentation site with Zensical": (
                                "reference/adr/"
                                "0007-publish-zensical-docs-site-on-github-pages.md"
                            )
                        }
                    ]
                },
                {
                    "Specifications": [
                        {
                            "Docs Site Specification": (
                                "reference/openspec/specs/docs-site/spec.md"
                            )
                        }
                    ]
                },
                {
                    "Change Archive": [
                        {
                            change: [
                                {
                                    f"Proposal — {change}": (
                                        f"reference/openspec/changes/archive/"
                                        f"{change}/proposal.md"
                                    )
                                },
                                {
                                    "ADR Review Manifest": (
                                        f"reference/openspec/changes/archive/"
                                        f"{change}/adr.md"
                                    )
                                },
                            ]
                        }
                    ]
                },
            ]
        }
        derived = tomllib.loads(docs_site.derive_config_text(config, [reference_nav]))
        expected = committed
        expected["project"]["docs_dir"] = ".site-src"
        expected["project"]["nav"] = expected["project"]["nav"] + [reference_nav]
        self.assertEqual(derived, expected)


class StageDocsTest(unittest.TestCase):
    def test_wipes_stale_files_from_previous_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            docs.mkdir()
            (docs / "index.md").write_text("# Home\n", encoding="utf-8")
            staging = root / ".site-src"
            staging.mkdir()
            (staging / "stale-page.md").write_text("# Stale\n", encoding="utf-8")
            docs_site.stage_docs(docs, staging, REPO_URL)
            self.assertFalse((staging / "stale-page.md").exists())
            self.assertTrue((staging / "index.md").is_file())

    def test_copies_the_whole_docs_tree_recursively(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            (docs / "sub").mkdir(parents=True)
            (docs / "index.md").write_text("# Home\n", encoding="utf-8")
            (docs / "sub" / "page.md").write_text("# Sub\n", encoding="utf-8")
            (docs / "sub" / "asset.png").write_bytes(b"\x89PNG fake")
            staging = root / ".site-src"
            docs_site.stage_docs(docs, staging, REPO_URL)
            self.assertTrue((staging / "index.md").is_file())
            self.assertTrue((staging / "sub" / "page.md").is_file())
            self.assertEqual(
                (staging / "sub" / "asset.png").read_bytes(), b"\x89PNG fake"
            )

    def test_rewrites_links_in_the_staged_copy_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            docs.mkdir()
            source = docs / "usage.md"
            source_text = "See the [glossary](../glossary/domain.md).\n"
            source.write_text(source_text, encoding="utf-8")
            staging = root / ".site-src"
            docs_site.stage_docs(docs, staging, REPO_URL)
            staged = (staging / "usage.md").read_text(encoding="utf-8")
            self.assertIn("(reference/glossary/domain.md)", staged)
            self.assertEqual(source.read_text(encoding="utf-8"), source_text)

    def test_reports_pages_staged_and_links_rewritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            docs.mkdir()
            (docs / "index.md").write_text(
                "[a](../glossary/domain.md)\n", encoding="utf-8"
            )
            (docs / "usage.md").write_text(
                "[b](../glossary/technical.md) [c](../README.md#quick-start)\n",
                encoding="utf-8",
            )
            (docs / "asset.png").write_bytes(b"\x89PNG fake")
            pages, rewritten = docs_site.stage_docs(
                docs, root / ".site-src", REPO_URL
            )
            self.assertEqual(pages, 2)
            self.assertEqual(rewritten, 3)

    def test_fails_with_clear_message_when_docs_dir_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(docs_site.DocsSiteError) as raised:
                docs_site.stage_docs(root / "docs", root / ".site-src", REPO_URL)
        self.assertIn("docs", str(raised.exception))


class StageReferenceRootTest(unittest.TestCase):
    """Per-root staging into the mirrored reference/ tree (design D1/D2).

    stage_reference_root copies a root's Markdown pages — minus the
    council/glossary-reference companions and non-Markdown files — to
    reference/<repo-path>, rewriting escaping links by the two-tier rule
    from each page's repository path.
    """

    def test_mirrors_glossary_repo_paths_under_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            glossary = root / "glossary"
            _write_files(glossary, {"domain.md": _GLOSSARY_PAGE})
            staging = root / ".site-src"
            docs_site.stage_reference_root(
                glossary, "glossary", staging, REPO_URL
            )
            self.assertTrue(
                (staging / "reference" / "glossary" / "domain.md").is_file()
            )

    def test_mirrors_adr_repo_paths_under_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adr = root / "adr"
            _write_files(
                adr,
                {
                    "0007-publish-zensical-docs-site-on-github-pages.md": (
                        "# Publish the docs site\n"
                    )
                },
            )
            staging = root / ".site-src"
            docs_site.stage_reference_root(adr, "adr", staging, REPO_URL)
            self.assertTrue(
                (
                    staging
                    / "reference"
                    / "adr"
                    / "0007-publish-zensical-docs-site-on-github-pages.md"
                ).is_file()
            )

    def test_mirrors_spec_repo_paths_under_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            specs = root / "specs"
            _write_files(specs, {"docs-site/spec.md": "# Docs Site spec\n"})
            staging = root / ".site-src"
            docs_site.stage_reference_root(
                specs, "openspec/specs", staging, REPO_URL
            )
            self.assertTrue(
                (
                    staging / "reference" / "openspec" / "specs" / "docs-site" / "spec.md"
                ).is_file()
            )

    def test_mirrors_archive_repo_paths_under_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "archive"
            _write_files(
                archive,
                {
                    "2026-11-20-modernize-docs-site-theme/proposal.md": (
                        "## Proposal\n"
                    )
                },
            )
            staging = root / ".site-src"
            docs_site.stage_reference_root(
                archive, "openspec/changes/archive", staging, REPO_URL
            )
            self.assertTrue(
                (
                    staging
                    / "reference"
                    / "openspec"
                    / "changes"
                    / "archive"
                    / "2026-11-20-modernize-docs-site-theme"
                    / "proposal.md"
                ).is_file()
            )

    def test_stages_only_markdown_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            glossary = root / "glossary"
            _write_files(glossary, {"domain.md": _GLOSSARY_PAGE})
            (glossary / ".gitkeep").write_text("", encoding="utf-8")
            (glossary / "logo.png").write_bytes(b"\x89PNG fake")
            staging = root / ".site-src"
            docs_site.stage_reference_root(glossary, "glossary", staging, REPO_URL)
            staged = sorted(
                path.relative_to(staging).as_posix()
                for path in staging.rglob("*")
                if path.is_file()
            )
            self.assertEqual(staged, ["reference/glossary/domain.md"])

    def test_stages_exactly_the_canonical_archive_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "archive"
            change = "2026-11-20-modernize-docs-site-theme"
            _write_files(
                archive,
                {
                    f"{change}/proposal.md": "## Proposal\n",
                    f"{change}/design.md": "## Design\n",
                    f"{change}/adr.md": "## ADR\n",
                    f"{change}/tasks.md": "## Tasks\n",
                    f"{change}/specs/docs-site/spec.md": "## Spec\n",
                    f"{change}/proposal.council.md": "# Council notes\n",
                    f"{change}/design-glossary-reference.md": "# Companion\n",
                    f"{change}/.openspec.yaml": "schema: change\n",
                },
            )
            staging = root / ".site-src"
            pages, _ = docs_site.stage_reference_root(
                archive, "openspec/changes/archive", staging, REPO_URL
            )
            staged = sorted(
                path.relative_to(staging).as_posix()
                for path in staging.rglob("*")
                if path.is_file()
            )
            self.assertEqual(
                staged,
                [
                    f"reference/openspec/changes/archive/{change}/adr.md",
                    f"reference/openspec/changes/archive/{change}/design.md",
                    f"reference/openspec/changes/archive/{change}/proposal.md",
                    f"reference/openspec/changes/archive/{change}/specs/docs-site/spec.md",
                    f"reference/openspec/changes/archive/{change}/tasks.md",
                ],
            )
            self.assertEqual(pages, 5)

    def test_skips_companions_outside_the_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adr = root / "adr"
            _write_files(
                adr,
                {
                    "0013-docs-site-reader-experience-config-only.md": (
                        "# ADR 0013\n"
                    ),
                    "0013-docs-site-reader-experience-config-only-glossary-reference.md": (
                        "# Companion\n"
                    ),
                    "0003-fenced-gherkin-single-source-validation-gate.council.md": (
                        "# Council notes\n"
                    ),
                },
            )
            staging = root / ".site-src"
            docs_site.stage_reference_root(adr, "adr", staging, REPO_URL)
            staged = sorted(
                path.relative_to(staging).as_posix()
                for path in staging.rglob("*")
                if path.is_file()
            )
            self.assertEqual(
                staged,
                ["reference/adr/0013-docs-site-reader-experience-config-only.md"],
            )

    def test_rewrites_escaping_links_from_the_page_repo_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adr = root / "adr"
            _write_files(
                adr,
                {
                    "0007-publish-zensical-docs-site-on-github-pages.md": (
                        "See the [README](../../README.md) and "
                        "[setup](../docs/setup.md).\n"
                    )
                },
            )
            staging = root / ".site-src"
            _, rewritten = docs_site.stage_reference_root(
                adr, "adr", staging, REPO_URL
            )
            staged = (
                staging
                / "reference"
                / "adr"
                / "0007-publish-zensical-docs-site-on-github-pages.md"
            ).read_text(encoding="utf-8")
            self.assertEqual(
                staged,
                "See the [README]"
                "(https://github.com/DUNE/hep-metadex/blob/main/README.md) "
                "and [setup](../../setup.md).\n",
            )
            self.assertEqual(rewritten, 2)

    def test_passes_geometry_preserving_links_through_byte_identical(self):
        # The byte-identical passthrough pins on a non-glossary root: a
        # staged glossary page is presentation-transformed by design
        # (design D1), so it never stages byte-identical, and the
        # composition suite holds the glossary-level passthrough — a
        # cell's geometry-preserving ../adr/ link rides its emitted
        # Definition row out unrewritten. Here an ADR page's
        # same-directory link already resolves by mirrored geometry to
        # the staged sibling ADR page, so staging copies it through
        # untouched.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adr = root / "adr"
            text = (
                "ADR-0005 [distributes the gate]"
                "(0005-distribute-spec-validation-ci-as-host-conditional-scaffolding.md).\n"
            )
            _write_files(
                adr, {"0007-publish-zensical-docs-site-on-github-pages.md": text}
            )
            staging = root / ".site-src"
            _, rewritten = docs_site.stage_reference_root(
                adr, "adr", staging, REPO_URL
            )
            staged = (
                staging
                / "reference"
                / "adr"
                / "0007-publish-zensical-docs-site-on-github-pages.md"
            ).read_text(encoding="utf-8")
            self.assertEqual(staged, text)
            self.assertEqual(rewritten, 0)

    def test_never_modifies_the_source_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adr = root / "adr"
            text = "Start with the [README](../../README.md).\n"
            source = adr / "0001-serve-experiments-via-readonly-store-references.md"
            _write_files(adr, {source.name: text})
            docs_site.stage_reference_root(
                adr, "adr", root / ".site-src", REPO_URL
            )
            self.assertEqual(source.read_text(encoding="utf-8"), text)

    def test_skips_a_missing_source_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staging = root / ".site-src"
            pages, rewritten = docs_site.stage_reference_root(
                root / "adr", "adr", staging, REPO_URL
            )
            self.assertEqual((pages, rewritten), (0, 0))
            self.assertFalse(staging.exists())

    def test_reports_pages_and_rewrites_for_one_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adr = root / "adr"
            _write_files(
                adr,
                {
                    "0001-serve-experiments-via-readonly-store-references.md": (
                        "[README](../../README.md)\n"
                    ),
                    "0002-dune-incubation-with-hsf-endorsement-trigger.md": (
                        "# No escaping links\n"
                    ),
                },
            )
            pages, rewritten = docs_site.stage_reference_root(
                adr, "adr", root / ".site-src", REPO_URL
            )
            self.assertEqual((pages, rewritten), (2, 1))


class GlossaryStagingCompositionTest(unittest.TestCase):
    """The glossary transform composed into reference staging (design D1).

    stage_reference_root composes transform_glossary_page ahead of
    rewrite_page_links for exactly the pages whose repository path sits
    under the glossary/ in-site root — identification is path-based, so
    a four-column term table under any other reference root stays flat.
    The staged glossary page therefore carries the transform's
    alphabetized per-term H2 blocks with the two-tier rewrite already
    applied over them: a cell's relative ADR link resolves by mirrored
    geometry to the staged ADR page, a cell's escaping link resolves to
    the GitHub tier inside the emitted Definition row — the block shape
    and the rewrite result coexist in the staged output — and fragments
    and fenced code blocks pass through the composition untouched. The
    composition is a staged-copy invariant: the glossary source file is
    never modified, a term appended to the source stages in its
    alphabetical position with no contributor discipline, and the
    page's H1 stays first, so the nav-title rule still titles the
    staged page.
    """

    def _glossary_page(self, data_rows: list[str]) -> str:
        """A glossary source page: the H1 over the kit-mandated table."""
        return (
            "# Glossary: Technical Terms\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            + "".join(f"{row}\n" for row in data_rows)
        )

    def _stage_glossary(self, root: Path, page_text: str) -> tuple[str, int]:
        """Stage a one-page ``glossary/`` root under ``root``.

        Returns the staged page's text — the page stages at
        ``reference/glossary/technical.md``, mirroring its repository
        path — and the number of links the staging pass reported
        rewritten.
        """
        glossary = root / "glossary"
        _write_files(glossary, {"technical.md": page_text})
        staging = root / ".site-src"
        _, rewritten = docs_site.stage_reference_root(
            glossary, "glossary", staging, REPO_URL
        )
        staged = (
            staging / "reference" / "glossary" / "technical.md"
        ).read_text(encoding="utf-8")
        return staged, rewritten

    def test_stages_a_glossary_page_as_term_blocks_resolving_the_cells_adr_link(self):
        adr_link = (
            "[ADR-0014]"
            "(../adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md)"
        )
        two_tier_definition = (
            f"The {adr_link} rule resolving a staged page's relative "
            "links in two tiers."
        )
        two_tier_use_when = "Describing how a staged page's links resolve."
        two_tier_avoid = "Rewriting absolute URLs."
        experiment_definition = (
            "A code repository holding one experiment's domain-specific "
            "specs, changes, and implementation."
        )
        experiment_use_when = (
            "Referring to a consuming repository like **DUNE Metadex**."
        )
        experiment_avoid = (
            "Using for the HEP Metadex reference repository itself."
        )
        page = self._glossary_page([
            f"| Two-tier link rewrite | {two_tier_definition} | "
            f"{two_tier_use_when} | {two_tier_avoid} |",
            f"| Experiment repository | {experiment_definition} | "
            f"{experiment_use_when} | {experiment_avoid} |",
        ])
        with tempfile.TemporaryDirectory() as tmp:
            staged, rewritten = self._stage_glossary(Path(tmp), page)
        # The cell's ADR link keeps its repository-relative shape:
        # staged at reference/glossary/technical.md, ../adr/<file>.md
        # already resolves by mirrored geometry to the staged
        # reference/adr/<file>.md page, so the two-tier rule passes it
        # through and the emitted Definition row carries it unchanged.
        self.assertEqual(
            staged,
            "# Glossary: Technical Terms\n"
            "\n"
            "## Experiment repository\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            f"| Definition | {experiment_definition} |\n"
            f"| Use When | {experiment_use_when} |\n"
            f"| Avoid | {experiment_avoid} |\n"
            "\n"
            "## Two-tier link rewrite\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            f"| Definition | {two_tier_definition} |\n"
            f"| Use When | {two_tier_use_when} |\n"
            f"| Avoid | {two_tier_avoid} |\n",
        )
        self.assertEqual(rewritten, 0)

    def test_rewrites_a_cells_github_tier_link_inside_the_emitted_definition_row(self):
        kit_definition = (
            "A versioned bundle of the kit's owned paths, listed in the "
            "[README](../README.md)."
        )
        kit_definition_rewritten = (
            "A versioned bundle of the kit's owned paths, listed in the "
            "[README](https://github.com/DUNE/hep-metadex/blob/main/README.md)."
        )
        kit_use_when = "Referring to a published kit version."
        kit_avoid = "Confusing with a repository tag."
        page = self._glossary_page([
            f"| Kit release | {kit_definition} | "
            f"{kit_use_when} | {kit_avoid} |",
        ])
        with tempfile.TemporaryDirectory() as tmp:
            staged, rewritten = self._stage_glossary(Path(tmp), page)
        # The transform's block shape and the rewrite's result coexist:
        # the Definition row — a line only the transform emits — carries
        # the GitHub-tier URL, not the cell's original relative link, so
        # the rewrite provably ran over the transformed text.
        self.assertEqual(
            staged,
            "# Glossary: Technical Terms\n"
            "\n"
            "## Kit release\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            f"| Definition | {kit_definition_rewritten} |\n"
            f"| Use When | {kit_use_when} |\n"
            f"| Avoid | {kit_avoid} |\n",
        )
        self.assertEqual(rewritten, 1)

    def test_preserves_a_cells_link_fragment_through_the_composition(self):
        adr_link = (
            "[ADR-0014]"
            "(../adr/0014-stage-reference-content-in-site-with-two-tier-link-rewrite.md#decision)"
        )
        definition = (
            f"The {adr_link} rule resolving a staged page's relative "
            "links in two tiers."
        )
        page = self._glossary_page([
            f"| Two-tier link rewrite | {definition} | "
            "Describing how a staged page's links resolve. | "
            "Rewriting absolute URLs. |",
        ])
        with tempfile.TemporaryDirectory() as tmp:
            staged, _ = self._stage_glossary(Path(tmp), page)
        self.assertIn(f"| Definition | {definition} |", staged)

    def test_passes_a_fenced_code_block_through_the_composition_untouched(self):
        kit_definition = "A versioned bundle of the kit's owned paths."
        kit_use_when = "Referring to a published kit version."
        kit_avoid = "Confusing with a repository tag."
        # The fence's link would resolve to the GitHub tier outside a
        # fence; inside one it is example text, and both the transform
        # (non-table lines pass verbatim) and the rewrite (fences are
        # skipped) must leave it byte-identical.
        fence = (
            "```text\n"
            "See [the README](../README.md) for the kit's owned paths.\n"
            "```\n"
        )
        page = (
            "# Glossary: Technical Terms\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            f"| Kit release | {kit_definition} | {kit_use_when} | "
            f"{kit_avoid} |\n"
            "\n"
            + fence
        )
        with tempfile.TemporaryDirectory() as tmp:
            staged, rewritten = self._stage_glossary(Path(tmp), page)
        self.assertEqual(
            staged,
            "# Glossary: Technical Terms\n"
            "\n"
            "## Kit release\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            f"| Definition | {kit_definition} |\n"
            f"| Use When | {kit_use_when} |\n"
            f"| Avoid | {kit_avoid} |\n"
            "\n"
            + fence,
        )
        self.assertEqual(rewritten, 0)

    def test_stages_the_term_blocks_without_editing_the_glossary_source(self):
        kit_definition = "A versioned bundle of the kit's owned paths."
        page = self._glossary_page([
            f"| Kit release | {kit_definition} | "
            "Referring to a published kit version. | "
            "Confusing with a repository tag. |",
        ])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staged, _ = self._stage_glossary(root, page)
            source = (root / "glossary" / "technical.md").read_text(
                encoding="utf-8"
            )
        # The transform is a staged-copy invariant: the staged page
        # carries the emitted Definition row while the source file on
        # disk stays byte-identical to what was written.
        self.assertIn(f"| Definition | {kit_definition} |", staged)
        self.assertEqual(source, page)

    def test_stages_a_non_glossary_page_with_the_same_four_column_table_flat(self):
        # The regression guard pinning path-based identification
        # (design D1): the same four-column term table — byte-identical
        # rows — under adr/ stages exactly as today, flat table with
        # only the link rewrite applied, so the composition cannot leak
        # beyond glossary/.
        definition = (
            "A versioned bundle of the kit's owned paths, listed in the "
            "[README](../README.md)."
        )
        definition_rewritten = (
            "A versioned bundle of the kit's owned paths, listed in the "
            "[README](https://github.com/DUNE/hep-metadex/blob/main/README.md)."
        )
        use_when = "Referring to a published kit version."
        avoid = "Confusing with a repository tag."
        page = (
            "# ADR-0001: Serve experiments via readonly store references\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            f"| Kit release | {definition} | {use_when} | {avoid} |\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adr = root / "adr"
            _write_files(
                adr,
                {"0001-serve-experiments-via-readonly-store-references.md": page},
            )
            staging = root / ".site-src"
            docs_site.stage_reference_root(adr, "adr", staging, REPO_URL)
            staged = (
                staging
                / "reference"
                / "adr"
                / "0001-serve-experiments-via-readonly-store-references.md"
            ).read_text(encoding="utf-8")
        self.assertEqual(
            staged,
            "# ADR-0001: Serve experiments via readonly store references\n"
            "\n"
            "| Term | Definition | Use When | Avoid |\n"
            "| --- | --- | --- | --- |\n"
            f"| Kit release | {definition_rewritten} | {use_when} | "
            f"{avoid} |\n",
        )

    def test_still_titles_the_staged_glossary_page_from_its_h1(self):
        # The transform preserves the page's H1-first shape, so the
        # nav-title rule — the staged page's first heading when it is
        # an H1 — keeps titling the Reference entry.
        page = self._glossary_page([
            "| Kit release | A versioned bundle of the kit's owned paths. "
            "| Referring to a published kit version. "
            "| Confusing with a repository tag. |",
        ])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            glossary = root / "glossary"
            _write_files(glossary, {"technical.md": page})
            staging = root / ".site-src"
            docs_site.stage_reference_root(glossary, "glossary", staging, REPO_URL)
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Glossary": [
                        {
                            "Glossary: Technical Terms": (
                                "reference/glossary/technical.md"
                            )
                        }
                    ]
                }
            ],
        )

    def test_stages_a_newly_appended_term_in_its_alphabetical_position(self):
        # No contributor discipline: the new term is appended at the
        # table's end, in insertion order, and re-running the staging
        # pass alone presents it in its alphabetical position — the
        # staged copy follows the source.
        hsf_row = (
            "| HSF affiliation | Endorsement by the HEP Software Foundation. "
            "| Referring to the legitimacy trigger. "
            "| Confusing with HSF GitHub hosting. |"
        )
        workflow_row = (
            "| Workflow scaffolding | The adopter-copied CI and agent-harness "
            "files. | Referring to the versioned kit output. "
            "| Confusing with repository-local tooling. |"
        )
        kit_row = (
            "| Kit release | A versioned bundle of the kit's owned paths. "
            "| Referring to a published kit version. "
            "| Confusing with a repository tag. |"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            glossary = root / "glossary"
            _write_files(
                glossary,
                {"technical.md": self._glossary_page([hsf_row, workflow_row])},
            )
            staging = root / ".site-src"
            docs_site.stage_reference_root(glossary, "glossary", staging, REPO_URL)
            (glossary / "technical.md").write_text(
                self._glossary_page([hsf_row, workflow_row, kit_row]),
                encoding="utf-8",
            )
            docs_site.stage_reference_root(glossary, "glossary", staging, REPO_URL)
            restaged = (
                staging / "reference" / "glossary" / "technical.md"
            ).read_text(encoding="utf-8")
        self.assertEqual(
            [
                line[3:]
                for line in restaged.splitlines()
                if line.startswith("## ")
            ],
            ["HSF affiliation", "Kit release", "Workflow scaffolding"],
        )


class StageSingleFileRootTest(unittest.TestCase):
    """Single-file staging into the mirrored reference/ tree (design D1).

    stage_single_file_root stages one repository-root Markdown file —
    CONTRIBUTING.md, and CHANGELOG.md as the second single-file root —
    at ``reference/<repo_path>``, rewriting its links by the two-tier
    rule from that repository path, exactly as a directory root stages
    its pages. A missing source stages nothing, mirroring the
    missing-root behavior, and the source file is never modified.
    """

    def test_stages_the_file_with_its_links_rewritten_from_the_repo_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = (
                "# Contributing\n"
                "\n"
                "See the [change lifecycle](docs/usage.md) and open issues "
                "through the [change form](.github/ISSUE_TEMPLATE/change.yml).\n"
            )
            _write_files(root, {"CONTRIBUTING.md": text})
            staging = root / ".site-src"
            pages, rewritten = docs_site.stage_single_file_root(
                root / "CONTRIBUTING.md", "CONTRIBUTING.md", staging, REPO_URL
            )
            staged = (
                staging / "reference" / "CONTRIBUTING.md"
            ).read_text(encoding="utf-8")
            self.assertEqual(
                staged,
                "# Contributing\n"
                "\n"
                "See the [change lifecycle](../usage.md) and open issues "
                "through the [change form]"
                "(https://github.com/DUNE/hep-metadex/blob/main/"
                ".github/ISSUE_TEMPLATE/change.yml).\n",
            )
            self.assertEqual((pages, rewritten), (1, 2))

    def test_never_modifies_the_source_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = "See the [change lifecycle](docs/usage.md).\n"
            source = root / "CONTRIBUTING.md"
            _write_files(root, {source.name: text})
            docs_site.stage_single_file_root(
                source, "CONTRIBUTING.md", root / ".site-src", REPO_URL
            )
            self.assertEqual(source.read_text(encoding="utf-8"), text)

    def test_skips_a_missing_source_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staging = root / ".site-src"
            pages, rewritten = docs_site.stage_single_file_root(
                root / "CONTRIBUTING.md", "CONTRIBUTING.md", staging, REPO_URL
            )
            self.assertEqual((pages, rewritten), (0, 0))
            self.assertFalse((staging / "reference" / "CONTRIBUTING.md").exists())

    def test_stages_changelog_at_the_mirrored_reference_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = (
                "# Changelog\n"
                "\n"
                "The format follows [Keep a Changelog]"
                "(https://keepachangelog.com/en/1.1.0/), and every entry "
                "references its change issues ([ADR-0009]"
                "(adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md)).\n"
                "\n"
                "## [1.2.2] - 2026-12-06\n"
                "\n"
                "[1.2.2]: https://github.com/DUNE/hep-metadex/releases/tag/v1.2.2\n"
            )
            _write_files(root, {"CHANGELOG.md": text})
            staging = root / ".site-src"
            pages, rewritten = docs_site.stage_single_file_root(
                root / "CHANGELOG.md", "CHANGELOG.md", staging, REPO_URL
            )
            staged = (
                staging / "reference" / "CHANGELOG.md"
            ).read_text(encoding="utf-8")
            self.assertEqual(staged, text)
            self.assertEqual((pages, rewritten), (1, 0))

    def test_never_modifies_the_changelog_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = (
                "# Changelog\n"
                "\n"
                "Every entry references its change issues ([ADR-0009]"
                "(adr/0009-distribute-workflow-scaffolding-as-versioned-kit-releases.md)).\n"
            )
            source = root / "CHANGELOG.md"
            _write_files(root, {source.name: text})
            docs_site.stage_single_file_root(
                source, "CHANGELOG.md", root / ".site-src", REPO_URL
            )
            self.assertEqual(source.read_text(encoding="utf-8"), text)

    def test_skips_a_missing_changelog_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staging = root / ".site-src"
            pages, rewritten = docs_site.stage_single_file_root(
                root / "CHANGELOG.md", "CHANGELOG.md", staging, REPO_URL
            )
            self.assertEqual((pages, rewritten), (0, 0))
            self.assertFalse((staging / "reference" / "CHANGELOG.md").exists())


class StageReferenceContentTest(unittest.TestCase):
    """The four-root staging driver main() wires to REPO_ROOT."""

    def test_stages_all_four_roots_in_one_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_files(
                root,
                {
                    "glossary/domain.md": _GLOSSARY_PAGE,
                    "adr/0007-publish-zensical-docs-site-on-github-pages.md": (
                        "# Publish the docs site\n"
                    ),
                    "openspec/specs/docs-site/spec.md": "# Docs Site spec\n",
                    "openspec/changes/archive/2026-11-20-modernize-docs-site-theme/proposal.md": (
                        "## Proposal\n"
                    ),
                },
            )
            staging = root / ".site-src"
            docs_site.stage_reference_content(
                _reference_roots(root), staging, REPO_URL
            )
            staged = {
                path.relative_to(staging).as_posix()
                for path in staging.rglob("*")
                if path.is_file()
            }
            self.assertEqual(
                staged,
                {
                    "reference/glossary/domain.md",
                    "reference/adr/0007-publish-zensical-docs-site-on-github-pages.md",
                    "reference/openspec/specs/docs-site/spec.md",
                    "reference/openspec/changes/archive/"
                    "2026-11-20-modernize-docs-site-theme/proposal.md",
                },
            )

    def test_reports_totals_across_all_roots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_files(
                root,
                {
                    "glossary/technical.md": _GLOSSARY_TECHNICAL_PAGE,
                    "adr/0007-publish-zensical-docs-site-on-github-pages.md": (
                        "[README](../../README.md)\n"
                    ),
                    "openspec/specs/docs-site/spec.md": "# Docs Site spec\n",
                    "openspec/changes/archive/2026-11-20-modernize-docs-site-theme/proposal.md": (
                        "## Proposal\n"
                    ),
                },
            )
            pages, rewritten = docs_site.stage_reference_content(
                _reference_roots(root), root / ".site-src", REPO_URL
            )
            self.assertEqual((pages, rewritten), (4, 1))

    def test_skips_missing_roots_without_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_files(root, {"glossary/domain.md": _GLOSSARY_PAGE})
            staging = root / ".site-src"
            pages, rewritten = docs_site.stage_reference_content(
                _reference_roots(root), staging, REPO_URL
            )
            self.assertEqual((pages, rewritten), (1, 0))
            self.assertTrue(
                (staging / "reference" / "glossary" / "domain.md").is_file()
            )

    def test_stages_reference_pages_alongside_docs_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_files(
                root,
                {
                    "docs/index.md": "# Home\n",
                    "glossary/domain.md": _GLOSSARY_PAGE,
                },
            )
            staging = root / ".site-src"
            docs_site.stage_docs(root / "docs", staging, REPO_URL)
            docs_site.stage_reference_content(
                {"glossary": root / "glossary"}, staging, REPO_URL
            )
            self.assertTrue((staging / "index.md").is_file())
            self.assertTrue(
                (staging / "reference" / "glossary" / "domain.md").is_file()
            )

    def test_removes_previous_run_leftovers_including_reference_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_files(
                root,
                {
                    "docs/index.md": "# Home\n",
                    "glossary/domain.md": _GLOSSARY_PAGE,
                },
            )
            staging = root / ".site-src"
            _write_files(
                staging,
                {
                    "stale-page.md": "# Stale\n",
                    "reference/glossary/stale.md": "# Stale\n",
                },
            )
            docs_site.stage_docs(root / "docs", staging, REPO_URL)
            docs_site.stage_reference_content(
                {"glossary": root / "glossary"}, staging, REPO_URL
            )
            self.assertFalse((staging / "stale-page.md").exists())
            self.assertFalse((staging / "reference" / "glossary" / "stale.md").exists())


class DeriveReferenceNavTest(unittest.TestCase):
    """The derived Reference section over the staged reference tree (design D2/D5).

    derive_reference_nav reads the staged ``reference/`` tree and returns
    the appended Reference section — Glossary, ADRs, Specifications,
    Change Archive — with deterministic titles (the page's first heading
    when it is an H1; artifact-plus-change labels for the H2-starting
    planning artifacts) and deterministic order, or None when no
    reference pages are staged. A staged CHANGELOG.md rides in that list
    as a direct titled entry — no subsection wrapper — between the
    Specifications and Change Archive subsections, keeping that position
    when the Specifications subsection stages nothing, and appearing
    only when the changelog page stages. Staged paths are relative to
    the staging root, and no staged file is modified: titles live in the
    derived config only.
    """

    def _stage(self, root: Path, files: dict[str, str]) -> Path:
        """Write a fake four-root tree under root, stage it, return staging.

        The changelog single-file root stages alongside the four
        directory roots; a tree without CHANGELOG.md stages no
        changelog page, mirroring the missing-root skip.
        """
        _write_files(root, files)
        staging = root / ".site-src"
        docs_site.stage_reference_content(_reference_roots(root), staging, REPO_URL)
        docs_site.stage_single_file_root(
            root / "CHANGELOG.md", "CHANGELOG.md", staging, REPO_URL
        )
        return staging

    def test_lists_the_four_subsections_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "glossary/domain.md": _GLOSSARY_PAGE,
                    "adr/0007-publish-zensical-docs-site-on-github-pages.md": (
                        "# ADR-0007: Publish the documentation site\n"
                    ),
                    "openspec/specs/docs-site/spec.md": "# Docs Site Specification\n",
                    "openspec/changes/archive/2026-11-20-modernize-docs-site-theme/proposal.md": (
                        "## Why\n"
                    ),
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(list(nav), ["Reference"])
        self.assertEqual(
            [list(section) for section in nav["Reference"]],
            [["Glossary"], ["ADRs"], ["Specifications"], ["Change Archive"]],
        )

    def test_titles_an_adr_page_by_its_h1_heading(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "adr/0007-publish-zensical-docs-site-on-github-pages.md": (
                        "# ADR-0007: Publish the documentation site with Zensical\n"
                    )
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "ADRs": [
                        {
                            "ADR-0007: Publish the documentation site with Zensical": (
                                "reference/adr/"
                                "0007-publish-zensical-docs-site-on-github-pages.md"
                            )
                        }
                    ]
                }
            ],
        )

    def test_titles_a_glossary_page_by_its_h1_heading(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp), {"glossary/domain.md": _GLOSSARY_PAGE}
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                }
            ],
        )

    def test_titles_a_spec_page_by_its_h1_heading(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {"openspec/specs/docs-site/spec.md": "# Docs Site Specification\n"},
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Specifications": [
                        {
                            "Docs Site Specification": (
                                "reference/openspec/specs/docs-site/spec.md"
                            )
                        }
                    ]
                }
            ],
        )

    def test_labels_h2_starting_archive_artifacts_with_artifact_and_change_names(self):
        change = "2026-11-20-modernize-docs-site-theme"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    f"openspec/changes/archive/{change}/proposal.md": "## Why\n",
                    f"openspec/changes/archive/{change}/design.md": "## Context\n",
                    f"openspec/changes/archive/{change}/adr.md": "## Decision\n",
                    f"openspec/changes/archive/{change}/tasks.md": "## 1. Batches\n",
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        group = nav["Reference"][0]["Change Archive"][0]
        self.assertEqual(list(group), [change])
        self.assertEqual(
            group[change],
            [
                {
                    f"Proposal — {change}": (
                        f"reference/openspec/changes/archive/{change}/proposal.md"
                    )
                },
                {
                    f"Design — {change}": (
                        f"reference/openspec/changes/archive/{change}/design.md"
                    )
                },
                {
                    f"ADR — {change}": (
                        f"reference/openspec/changes/archive/{change}/adr.md"
                    )
                },
                {
                    f"Tasks — {change}": (
                        f"reference/openspec/changes/archive/{change}/tasks.md"
                    )
                },
            ],
        )

    def test_titles_an_archive_artifact_by_its_h1_when_it_has_one(self):
        change = "2026-11-20-modernize-docs-site-theme"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    f"openspec/changes/archive/{change}/adr.md": (
                        "# ADR Review Manifest\n"
                    )
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"][0]["Change Archive"],
            [
                {
                    change: [
                        {
                            "ADR Review Manifest": (
                                f"reference/openspec/changes/archive/{change}/adr.md"
                            )
                        }
                    ]
                }
            ],
        )

    def test_titles_an_archived_spec_delta_by_its_h1(self):
        change = "2026-11-20-modernize-docs-site-theme"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    f"openspec/changes/archive/{change}/proposal.md": "## Why\n",
                    f"openspec/changes/archive/{change}/specs/docs-site/spec.md": (
                        "# Docs Site Specification\n"
                    ),
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        group = nav["Reference"][0]["Change Archive"][0]
        self.assertEqual(
            group[change],
            [
                {
                    f"Proposal — {change}": (
                        f"reference/openspec/changes/archive/{change}/proposal.md"
                    )
                },
                {
                    "Docs Site Specification": (
                        f"reference/openspec/changes/archive/{change}/specs/"
                        "docs-site/spec.md"
                    )
                },
            ],
        )

    def test_orders_a_change_group_proposal_design_adr_tasks_then_spec_deltas(self):
        change = "2026-11-09-adopt-python-uv-toolchain"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    f"openspec/changes/archive/{change}/tasks.md": "## 1. Batches\n",
                    f"openspec/changes/archive/{change}/specs/zebra-capability/spec.md": (
                        "# Zebra Capability Specification\n"
                    ),
                    f"openspec/changes/archive/{change}/proposal.md": "## Why\n",
                    f"openspec/changes/archive/{change}/specs/docs-site/spec.md": (
                        "# Docs Site Specification\n"
                    ),
                    f"openspec/changes/archive/{change}/adr.md": "## Decision\n",
                    f"openspec/changes/archive/{change}/design.md": "## Context\n",
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        group = nav["Reference"][0]["Change Archive"][0]
        self.assertEqual(
            [next(iter(entry)) for entry in group[change]],
            [
                f"Proposal — {change}",
                f"Design — {change}",
                f"ADR — {change}",
                f"Tasks — {change}",
                "Docs Site Specification",
                "Zebra Capability Specification",
            ],
        )

    def test_sorts_flat_subsection_pages_by_staged_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "adr/0002-dune-incubation-with-hsf-endorsement-trigger.md": (
                        "# ADR-0002: DUNE incubation with HSF endorsement\n"
                    ),
                    "adr/0001-serve-experiments-via-readonly-store-references.md": (
                        "# ADR-0001: Serve experiments through read-only references\n"
                    ),
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            [list(entry.values()) for entry in nav["Reference"][0]["ADRs"]],
            [
                ["reference/adr/0001-serve-experiments-via-readonly-store-references.md"],
                ["reference/adr/0002-dune-incubation-with-hsf-endorsement-trigger.md"],
            ],
        )

    def test_sorts_change_groups_by_change_dir_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "openspec/changes/archive/2026-11-20-beta-theme-change/proposal.md": (
                        "## Why\n"
                    ),
                    "openspec/changes/archive/2026-11-06-alpha-toolchain-change/proposal.md": (
                        "## Why\n"
                    ),
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            [list(group) for group in nav["Reference"][0]["Change Archive"]],
            [["2026-11-06-alpha-toolchain-change"], ["2026-11-20-beta-theme-change"]],
        )

    def test_derives_an_identical_structure_on_a_second_pass(self):
        files = {
            "glossary/technical.md": _GLOSSARY_TECHNICAL_PAGE,
            "adr/0001-serve-experiments-via-readonly-store-references.md": (
                "# ADR-0001: Serve experiments through read-only references\n"
            ),
            "openspec/specs/docs-site/spec.md": "# Docs Site Specification\n",
            "openspec/changes/archive/2026-11-20-modernize-docs-site-theme/proposal.md": (
                "## Why\n"
            ),
        }
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(Path(tmp), files)
            first = docs_site.derive_reference_nav(staging)
            second = docs_site.derive_reference_nav(staging)
        self.assertEqual(first, second)

    def test_returns_none_when_no_reference_pages_are_staged(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = Path(tmp) / ".site-src"
            staging.mkdir()
            self.assertIsNone(docs_site.derive_reference_nav(staging))
            (staging / "reference").mkdir()
            self.assertIsNone(docs_site.derive_reference_nav(staging))

    def test_omits_subsections_with_no_staged_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp), {"glossary/domain.md": _GLOSSARY_PAGE}
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                }
            ],
        )

    def test_fails_loudly_when_a_page_has_no_h1_and_no_artifact_label(self):
        # The page still stages — the table satisfies the glossary
        # transform, which passes the H2-first line through verbatim —
        # but the nav-title rule finds no H1, so the derivation fails
        # loudly rather than publish a guessed entry.
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "glossary/technical.md": (
                        "## Technical Terms\n"
                        "\n"
                        "| Term | Definition | Use When | Avoid |\n"
                        "| --- | --- | --- | --- |\n"
                        "| Kit release | A versioned bundle of the kit's "
                        "owned paths. | Referring to a published kit "
                        "version. | Confusing with a repository tag. |\n"
                    )
                },
            )
            with self.assertRaises(docs_site.DocsSiteError) as raised:
                docs_site.derive_reference_nav(staging)
        self.assertIn("reference/glossary/technical.md", str(raised.exception))

    def test_ignores_fenced_heading_lookalikes_when_titling(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "glossary/domain.md": (
                        "```text\n"
                        "## Not a heading\n"
                        "```\n"
                        "# Glossary: Domain Terms\n"
                        "\n"
                        "| Term | Definition | Use When | Avoid |\n"
                        "| --- | --- | --- | --- |\n"
                        "| Kit release | A versioned bundle of the kit's "
                        "owned paths. | Referring to a published kit "
                        "version. | Confusing with a repository tag. |\n"
                    )
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"][0]["Glossary"],
            [{"Glossary: Domain Terms": "reference/glossary/domain.md"}],
        )

    def test_derives_the_full_section_over_all_four_staged_roots(self):
        change = "2026-11-20-modernize-docs-site-theme"
        earlier = "2026-11-09-adopt-python-uv-toolchain"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "glossary/technical.md": _GLOSSARY_TECHNICAL_PAGE,
                    "glossary/domain.md": _GLOSSARY_PAGE,
                    "adr/0002-dune-incubation-with-hsf-endorsement-trigger.md": (
                        "# ADR-0002: DUNE incubation with HSF endorsement trigger\n"
                    ),
                    "adr/0001-serve-experiments-via-readonly-store-references.md": (
                        "# ADR-0001: Serve experiments through read-only references\n"
                    ),
                    "openspec/specs/docs-site/spec.md": "# Docs Site Specification\n",
                    "openspec/specs/store-identity/spec.md": (
                        "# Store Identity Specification\n"
                    ),
                    f"openspec/changes/archive/{change}/tasks.md": "## 1. Batches\n",
                    f"openspec/changes/archive/{change}/specs/docs-site/spec.md": (
                        "# Docs Site Specification\n"
                    ),
                    f"openspec/changes/archive/{change}/proposal.md": "## Why\n",
                    f"openspec/changes/archive/{change}/adr.md": (
                        "# ADR Review Manifest\n"
                    ),
                    f"openspec/changes/archive/{change}/design.md": "## Context\n",
                    f"openspec/changes/archive/{earlier}/proposal.md": "## Why\n",
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav,
            {
                "Reference": [
                    {
                        "Glossary": [
                            {
                                "Glossary: Domain Terms": (
                                    "reference/glossary/domain.md"
                                )
                            },
                            {
                                "Glossary: Technical Terms": (
                                    "reference/glossary/technical.md"
                                )
                            },
                        ]
                    },
                    {
                        "ADRs": [
                            {
                                "ADR-0001: Serve experiments through read-only references": (
                                    "reference/adr/"
                                    "0001-serve-experiments-via-readonly-store-references.md"
                                )
                            },
                            {
                                "ADR-0002: DUNE incubation with HSF endorsement trigger": (
                                    "reference/adr/"
                                    "0002-dune-incubation-with-hsf-endorsement-trigger.md"
                                )
                            },
                        ]
                    },
                    {
                        "Specifications": [
                            {
                                "Docs Site Specification": (
                                    "reference/openspec/specs/docs-site/spec.md"
                                )
                            },
                            {
                                "Store Identity Specification": (
                                    "reference/openspec/specs/store-identity/spec.md"
                                )
                            },
                        ]
                    },
                    {
                        "Change Archive": [
                            {
                                earlier: [
                                    {
                                        f"Proposal — {earlier}": (
                                            f"reference/openspec/changes/archive/"
                                            f"{earlier}/proposal.md"
                                        )
                                    }
                                ]
                            },
                            {
                                change: [
                                    {
                                        f"Proposal — {change}": (
                                            f"reference/openspec/changes/archive/"
                                            f"{change}/proposal.md"
                                        )
                                    },
                                    {
                                        f"Design — {change}": (
                                            f"reference/openspec/changes/archive/"
                                            f"{change}/design.md"
                                        )
                                    },
                                    {
                                        "ADR Review Manifest": (
                                            f"reference/openspec/changes/archive/"
                                            f"{change}/adr.md"
                                        )
                                    },
                                    {
                                        f"Tasks — {change}": (
                                            f"reference/openspec/changes/archive/"
                                            f"{change}/tasks.md"
                                        )
                                    },
                                    {
                                        "Docs Site Specification": (
                                            f"reference/openspec/changes/archive/"
                                            f"{change}/specs/docs-site/spec.md"
                                        )
                                    },
                                ]
                            },
                        ]
                    },
                ]
            },
        )

    def test_carries_the_staged_changelog_between_specifications_and_archive(self):
        change = "2026-11-20-modernize-docs-site-theme"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "CHANGELOG.md": _CHANGELOG_PAGE,
                    "glossary/domain.md": _GLOSSARY_PAGE,
                    "adr/0007-publish-zensical-docs-site-on-github-pages.md": (
                        "# ADR-0007: Publish the documentation site\n"
                    ),
                    "openspec/specs/docs-site/spec.md": "# Docs Site Specification\n",
                    f"openspec/changes/archive/{change}/proposal.md": "## Why\n",
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                },
                {
                    "ADRs": [
                        {
                            "ADR-0007: Publish the documentation site": (
                                "reference/adr/"
                                "0007-publish-zensical-docs-site-on-github-pages.md"
                            )
                        }
                    ]
                },
                {
                    "Specifications": [
                        {
                            "Docs Site Specification": (
                                "reference/openspec/specs/docs-site/spec.md"
                            )
                        }
                    ]
                },
                {"Changelog": "reference/CHANGELOG.md"},
                {
                    "Change Archive": [
                        {
                            change: [
                                {
                                    f"Proposal — {change}": (
                                        f"reference/openspec/changes/archive/"
                                        f"{change}/proposal.md"
                                    )
                                }
                            ]
                        }
                    ]
                },
            ],
        )

    def test_titles_the_staged_changelog_entry_by_its_h1_heading(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "CHANGELOG.md": (
                        "# Release History\n"
                        "\n"
                        "All notable changes to the kit are documented in this "
                        "file.\n"
                    ),
                    "glossary/domain.md": _GLOSSARY_PAGE,
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                },
                {"Release History": "reference/CHANGELOG.md"},
            ],
        )

    def test_keeps_the_changelog_position_when_specifications_pages_are_absent(self):
        change = "2026-11-20-modernize-docs-site-theme"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "CHANGELOG.md": _CHANGELOG_PAGE,
                    "glossary/domain.md": _GLOSSARY_PAGE,
                    f"openspec/changes/archive/{change}/proposal.md": "## Why\n",
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                },
                {"Changelog": "reference/CHANGELOG.md"},
                {
                    "Change Archive": [
                        {
                            change: [
                                {
                                    f"Proposal — {change}": (
                                        f"reference/openspec/changes/archive/"
                                        f"{change}/proposal.md"
                                    )
                                }
                            ]
                        }
                    ]
                },
            ],
        )

    def test_omits_the_changelog_entry_when_the_page_does_not_stage(self):
        change = "2026-11-20-modernize-docs-site-theme"
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "glossary/domain.md": _GLOSSARY_PAGE,
                    "adr/0007-publish-zensical-docs-site-on-github-pages.md": (
                        "# ADR-0007: Publish the documentation site\n"
                    ),
                    "openspec/specs/docs-site/spec.md": "# Docs Site Specification\n",
                    f"openspec/changes/archive/{change}/proposal.md": "## Why\n",
                },
            )
            nav = docs_site.derive_reference_nav(staging)
        self.assertEqual(
            nav["Reference"],
            [
                {
                    "Glossary": [
                        {"Glossary: Domain Terms": "reference/glossary/domain.md"}
                    ]
                },
                {
                    "ADRs": [
                        {
                            "ADR-0007: Publish the documentation site": (
                                "reference/adr/"
                                "0007-publish-zensical-docs-site-on-github-pages.md"
                            )
                        }
                    ]
                },
                {
                    "Specifications": [
                        {
                            "Docs Site Specification": (
                                "reference/openspec/specs/docs-site/spec.md"
                            )
                        }
                    ]
                },
                {
                    "Change Archive": [
                        {
                            change: [
                                {
                                    f"Proposal — {change}": (
                                        f"reference/openspec/changes/archive/"
                                        f"{change}/proposal.md"
                                    )
                                }
                            ]
                        }
                    ]
                },
            ],
        )

    def test_adds_no_front_matter_to_any_staged_file(self):
        # The byte-identical loop needs a root the presentation
        # transform never touches: a staged glossary page is
        # transformed by design (design D1), so its staged shape is
        # pinned by the composition suite, and this pass pins the
        # derivation's no-write rule over non-glossary staged files.
        files = {
            "openspec/specs/store-identity/spec.md": (
                "# Store Identity Specification\n"
            ),
            "adr/0001-serve-experiments-via-readonly-store-references.md": (
                "# ADR-0001: Serve experiments through read-only references\n"
            ),
            "openspec/specs/docs-site/spec.md": "# Docs Site Specification\n",
            "openspec/changes/archive/2026-11-20-modernize-docs-site-theme/proposal.md": (
                "## Why\n"
            ),
        }
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(Path(tmp), files)
            docs_site.derive_reference_nav(staging)
            for relative, text in files.items():
                staged = staging / "reference" / relative
                self.assertEqual(staged.read_text(encoding="utf-8"), text)


class DeriveGeneratedNavTest(unittest.TestCase):
    """The ordered generated sections: Contributing, then Reference (design D2/D4).

    derive_generated_nav reads the staged tree and returns the generated
    nav sections as an ordered list: the Contributing section first —
    one section per single-file root the derivation titles, its one
    entry titled by the existing H1 rule — then the Reference section
    :func:`derive_reference_nav` builds. The staged changelog generates
    no top-level section of its own: it rides inside the Reference
    section, so the Contributing section keeps its position and shape
    when the changelog stages. A section with no staged pages is
    omitted, and when neither has any the derivation returns None so
    the caller appends nothing.
    """

    def _stage(self, root: Path, files: dict[str, str]) -> Path:
        """Write fake single-file and reference roots under root, stage all."""
        _write_files(root, files)
        staging = root / ".site-src"
        docs_site.stage_reference_content(_reference_roots(root), staging, REPO_URL)
        docs_site.stage_single_file_root(
            root / "CONTRIBUTING.md", "CONTRIBUTING.md", staging, REPO_URL
        )
        docs_site.stage_single_file_root(
            root / "CHANGELOG.md", "CHANGELOG.md", staging, REPO_URL
        )
        return staging

    def test_lists_contributing_before_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "CONTRIBUTING.md": "# Contributing\n",
                    "glossary/domain.md": _GLOSSARY_PAGE,
                },
            )
            nav = docs_site.derive_generated_nav(staging)
        self.assertEqual(
            nav,
            [
                {"Contributing": [{"Contributing": "reference/CONTRIBUTING.md"}]},
                {
                    "Reference": [
                        {
                            "Glossary": [
                                {
                                    "Glossary: Domain Terms": (
                                        "reference/glossary/domain.md"
                                    )
                                }
                            ]
                        }
                    ]
                },
            ],
        )

    def test_titles_the_file_root_entry_by_its_h1_heading(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "CONTRIBUTING.md": "# Contribution Guide\n",
                    "glossary/domain.md": _GLOSSARY_PAGE,
                },
            )
            nav = docs_site.derive_generated_nav(staging)
        self.assertEqual(
            nav[0],
            {"Contributing": [{"Contribution Guide": "reference/CONTRIBUTING.md"}]},
        )

    def test_adds_no_top_level_changelog_section_when_the_changelog_stages(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "CONTRIBUTING.md": "# Contributing\n",
                    "CHANGELOG.md": _CHANGELOG_PAGE,
                    "glossary/domain.md": _GLOSSARY_PAGE,
                },
            )
            nav = docs_site.derive_generated_nav(staging)
        self.assertEqual(
            nav,
            [
                {"Contributing": [{"Contributing": "reference/CONTRIBUTING.md"}]},
                {
                    "Reference": [
                        {
                            "Glossary": [
                                {
                                    "Glossary: Domain Terms": (
                                        "reference/glossary/domain.md"
                                    )
                                }
                            ]
                        },
                        {"Changelog": "reference/CHANGELOG.md"},
                    ]
                },
            ],
        )

    def test_keeps_the_contributing_section_first_when_the_changelog_stages(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp),
                {
                    "CONTRIBUTING.md": "# Contributing\n",
                    "CHANGELOG.md": _CHANGELOG_PAGE,
                    "glossary/domain.md": _GLOSSARY_PAGE,
                },
            )
            nav = docs_site.derive_generated_nav(staging)
        self.assertEqual(
            nav[0],
            {"Contributing": [{"Contributing": "reference/CONTRIBUTING.md"}]},
        )

    def test_omits_reference_when_only_the_file_root_is_staged(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(Path(tmp), {"CONTRIBUTING.md": "# Contributing\n"})
            nav = docs_site.derive_generated_nav(staging)
        self.assertEqual(
            nav, [{"Contributing": [{"Contributing": "reference/CONTRIBUTING.md"}]}]
        )

    def test_omits_contributing_when_the_file_root_page_is_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(
                Path(tmp), {"glossary/domain.md": _GLOSSARY_PAGE}
            )
            nav = docs_site.derive_generated_nav(staging)
        self.assertEqual(
            nav,
            [
                {
                    "Reference": [
                        {
                            "Glossary": [
                                {
                                    "Glossary: Domain Terms": (
                                        "reference/glossary/domain.md"
                                    )
                                }
                            ]
                        }
                    ]
                }
            ],
        )

    def test_returns_none_when_nothing_is_staged(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = Path(tmp) / ".site-src"
            staging.mkdir()
            self.assertIsNone(docs_site.derive_generated_nav(staging))
            (staging / "reference").mkdir()
            self.assertIsNone(docs_site.derive_generated_nav(staging))

    def test_fails_loudly_when_the_file_root_page_has_no_h1(self):
        with tempfile.TemporaryDirectory() as tmp:
            staging = self._stage(Path(tmp), {"CONTRIBUTING.md": "## Pull Requests\n"})
            with self.assertRaises(docs_site.DocsSiteError) as raised:
                docs_site.derive_generated_nav(staging)
        self.assertIn("reference/CONTRIBUTING.md", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
