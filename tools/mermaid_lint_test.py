"""Unit tests for tools/mermaid_lint.py — stdlib unittest only.

The lint is a pure working-tree scan — no git, no network, no Mermaid
parse — so every test builds a scratch corpus (markdown files carrying
fenced mermaid blocks under scratch openspec/, docs/, and README.md
surfaces) in the approved scratch area and runs the lint against it;
the real repository tree is never touched. Verdicts are exercised
through run_lint(); the loud out-of-corpus failures and the exit codes
go through main(), whose repository root resolves from the current
working directory exactly as the bare CI invocation sees it — so
stderr and the return code are observed exactly as CI sees them.

Run from the repository root:

    uv run python -m unittest discover -s tools -p "*_test.py"
"""

import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

# tools/ is not a package; load the module under test by file path so
# `python -m unittest discover -s tools` works without __init__.py.
_MODULE_PATH = Path(__file__).resolve().parent / "mermaid_lint.py"
_SPEC = importlib.util.spec_from_file_location("mermaid_lint", _MODULE_PATH)
mermaid_lint = importlib.util.module_from_spec(_SPEC)
sys.modules["mermaid_lint"] = mermaid_lint
_SPEC.loader.exec_module(mermaid_lint)

# The approved scratch area for the scratch corpora the suite builds.
SCRATCH_DIR = Path("/tmp/opencode")

# The hazard class names as the verdict output prints them.
SEMICOLON_CLASS = "semicolon"
BARE_HASH_CLASS = "bare-hash"
TAG_CLASS = "tag"

# Diagram lines the fixtures reuse.
FLOWCHART_BARE_HASH_LINE = 'BOARD["Projects board #43"]'
SEQUENCE_BARE_HASH_LINE = "G->>G: find merged commits carrying (#35)"


def scratch_dir() -> tempfile.TemporaryDirectory:
    """A temporary directory under the approved scratch area."""
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=SCRATCH_DIR)


def make_repo(path: Path, files: dict[str, str] | None = None) -> Path:
    """A scratch repository root carrying corpus markdown files.

    ``files`` maps repo-relative POSIX paths to file content; parent
    directories are created as needed so nested corpus surfaces (for
    example openspec/changes/<change>/design.md) cost nothing.
    """
    repo = path
    repo.mkdir(parents=True)
    for name, content in (files or {}).items():
        target = repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    return repo


def mermaid_block(*lines: str) -> str:
    """A fenced mermaid block carrying the given flush-left diagram lines."""
    return "```mermaid\n" + "\n".join(lines) + "\n```\n"


def markdown(*blocks: str) -> str:
    """A markdown document carrying the given fenced blocks under a heading."""
    return "# Scratch document\n\n" + "\n".join(blocks)


def run_lint_captured(
    repo: Path, paths: list[Path] | None = None
) -> tuple[int, str]:
    """Run the lint against ``repo``'s corpus (or exactly ``paths``) and
    return its exit code and captured stdout."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = mermaid_lint.run_lint(repo, paths)
    return code, out.getvalue()


def run_main_captured(args: list[str], cwd: Path) -> tuple[int, str, str]:
    """Run main() from ``cwd`` and return its code, stdout, and stderr.

    ``main`` resolves the repository root from the current working
    directory, so the scratch repository becomes the repo by chdir —
    the same resolution the bare CI invocation relies on.
    """
    previous = Path.cwd()
    os.chdir(cwd)
    try:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                code = mermaid_lint.main(args)
    finally:
        os.chdir(previous)
    return code, out.getvalue(), errors.getvalue()


def fail_lines(output: str) -> list[str]:
    """The FAIL verdict lines in captured output."""
    return [line for line in output.splitlines() if line.startswith("FAIL")]


class CorpusScanTest(unittest.TestCase):
    """The default corpus scan and the explicit-path invocation surface."""

    def test_the_default_scan_finds_blocks_in_all_three_corpus_surfaces(self):
        hazard = markdown(mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE))
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "openspec/changes/scratch/design.md": hazard,
                    "docs/y.md": hazard,
                    "README.md": hazard,
                },
            )
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 3)
        self.assertIn("openspec/changes/scratch/design.md", output)
        self.assertIn("docs/y.md", output)
        self.assertIn("README.md", output)

    def test_the_default_scan_passes_with_zero_blocks_when_no_surface_exists(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)
        self.assertRegex(output, r"\b0\b")

    def test_non_markdown_files_under_corpus_directories_are_not_scanned(self):
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "openspec/diagram.txt": markdown(
                        mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE)
                    ),
                    "docs/clean.md": markdown(
                        mermaid_block("flowchart LR", 'A["Clean"]')
                    ),
                    "README.md": markdown(
                        mermaid_block("flowchart LR", 'B["Clean"]')
                    ),
                },
            )
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_a_mermaid_block_after_a_non_mermaid_fence_is_still_found(self):
        content = (
            "# Scratch document\n"
            "\n"
            "```text\n"
            'TEXT["Text sample #43"]\n'
            "```\n"
            "\n"
            + mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE)
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/fences.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 1)
        self.assertIn(FLOWCHART_BARE_HASH_LINE, output)
        self.assertNotIn("Text sample #43", output)

    def test_an_explicit_file_path_scans_exactly_that_file(self):
        hazard = markdown(mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE))
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "openspec/changes/scratch/design.md": hazard,
                    "docs/beta.md": hazard,
                    "README.md": hazard,
                },
            )
            code, output = run_lint_captured(
                repo, [Path("openspec/changes/scratch/design.md")]
            )
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 1)
        self.assertIn("openspec/changes/scratch/design.md", output)
        self.assertNotIn("docs/beta.md", output)

    def test_an_explicit_clean_file_names_only_its_own_block_count(self):
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "docs/only.md": markdown(
                        mermaid_block("flowchart LR", 'A["Clean"]'),
                        mermaid_block("flowchart TD", 'B["Also clean"]'),
                    ),
                    "openspec/other.md": markdown(
                        mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE),
                        mermaid_block("flowchart LR", 'C["Clean"]'),
                        mermaid_block("flowchart LR", 'D["Clean"]'),
                    ),
                },
            )
            code, output = run_lint_captured(repo, [Path("docs/only.md")])
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)
        self.assertRegex(output, r"\b2\b")

    def test_an_explicit_directory_path_scans_the_markdown_under_it(self):
        hazard = markdown(mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE))
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "docs/one.md": hazard,
                    "docs/two.md": hazard,
                    "openspec/elsewhere.md": hazard,
                },
            )
            code, output = run_lint_captured(repo, [Path("docs")])
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 2)
        self.assertIn("docs/one.md", output)
        self.assertIn("docs/two.md", output)
        self.assertNotIn("openspec/elsewhere.md", output)

    def test_an_explicit_readme_path_scans_only_the_readme(self):
        hazard = markdown(mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE))
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "README.md": hazard,
                    "docs/clean.md": markdown(
                        mermaid_block("flowchart LR", 'A["Clean"]')
                    ),
                },
            )
            code, output = run_lint_captured(repo, [Path("README.md")])
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 1)
        self.assertIn("README.md", output)


class LoudFailureTest(unittest.TestCase):
    """A named path outside the corpus is never a silent empty scan."""

    def test_an_out_of_corpus_path_fails_loudly_through_main(self):
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "notes/outside.md": markdown(
                        mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE)
                    ),
                    "docs/clean.md": markdown(
                        mermaid_block("flowchart LR", 'A["Clean"]')
                    ),
                },
            )
            code, _, errors = run_main_captured(["notes/outside.md"], repo)
        self.assertEqual(code, 1)
        self.assertIn("mermaid_lint:", errors)
        self.assertIn("outside.md", errors)

    def test_a_path_that_does_not_exist_fails_loudly_through_main(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"README.md": "# Empty\n"})
            code, _, errors = run_main_captured(["openspec/missing.md"], repo)
        self.assertEqual(code, 1)
        self.assertIn("mermaid_lint:", errors)
        self.assertIn("missing.md", errors)


class ClassificationTest(unittest.TestCase):
    """Block classification against the v1 taxonomy."""

    def test_an_unclassified_kind_is_reported_unchecked_without_failing(self):
        content = markdown(
            mermaid_block("pie", '"Canonical": 70', '"Other": 30'),
            mermaid_block("flowchart LR", 'A["Clean"]'),
            mermaid_block("flowchart TD", 'B["Also clean"]'),
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/kinds.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)
        self.assertRegex(output, r"\b3\b")  # the scanned count includes it
        self.assertRegex(output, r"\b1\b")  # the unchecked count

    def test_an_empty_block_and_a_comment_only_block_are_unchecked(self):
        content = markdown(mermaid_block(), mermaid_block("%% only a comment"))
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/empty.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)
        self.assertRegex(output, r"\b2\b")

    def test_a_leading_comment_does_not_hide_the_block_kind(self):
        content = markdown(
            mermaid_block(
                "%% the diagram kind sits below",
                "flowchart LR",
                FLOWCHART_BARE_HASH_LINE,
            )
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/commented.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn(FLOWCHART_BARE_HASH_LINE, output)

    def test_both_regions_route_bare_hash_findings_with_per_region_remedies(self):
        content = markdown(
            mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE),
            mermaid_block("sequenceDiagram", SEQUENCE_BARE_HASH_LINE),
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/routing.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 2)
        self.assertGreaterEqual(output.count(BARE_HASH_CLASS), 2)
        self.assertIn("#35;", output)  # the flowchart-label remedy
        self.assertIn("reword", output)  # the sequence-message remedy


class HazardClassTest(unittest.TestCase):
    """The three hazard classes, their allowlists, and their residue."""

    def test_a_bare_hash_in_a_flowchart_quoted_label_fails_naming_the_entity_fix(
        self,
    ):
        content = markdown(mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE))
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/labels.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn("FAIL", output)
        self.assertIn(BARE_HASH_CLASS, output)
        self.assertIn(FLOWCHART_BARE_HASH_LINE, output)
        self.assertIn("#35;", output)

    def test_a_bare_hash_fires_in_every_quoted_label_shape(self):
        content = markdown(
            mermaid_block(
                "flowchart LR",
                'A["Square #43"]',
                'B("Round #43")',
                'C{"Brace #43"}',
            )
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/shapes.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 3)

    def test_a_bare_hash_in_a_sequence_message_fails_naming_reword_not_the_entity(
        self,
    ):
        content = markdown(mermaid_block("sequenceDiagram", SEQUENCE_BARE_HASH_LINE))
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/messages.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn(BARE_HASH_CLASS, output)
        self.assertIn(SEQUENCE_BARE_HASH_LINE, output)
        self.assertIn("reword", output)
        self.assertNotIn("#35;", output)

    def test_the_sequence_message_region_covers_every_colon_bearing_statement_line(
        self,
    ):
        content = markdown(
            mermaid_block(
                "sequenceDiagram",
                "G-->G: dashed message carrying (#35)",
                "Note over G: merged (#43) count",
            )
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/region.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 2)
        self.assertGreaterEqual(output.count(BARE_HASH_CLASS), 2)
        self.assertIn("G-->G: dashed message carrying (#35)", output)
        self.assertIn("Note over G: merged (#43) count", output)

    def test_a_semicolon_in_a_sequence_message_fails_with_the_semicolon_class(self):
        content = markdown(
            mermaid_block("sequenceDiagram", "D->>D: Start; backfill the archive")
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/semicolons.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn(SEMICOLON_CLASS, output)
        self.assertIn("D->>D: Start; backfill the archive", output)
        self.assertIn("reword", output)

    def test_a_semicolon_in_a_non_message_statement_line_fails(self):
        content = markdown(
            mermaid_block(
                "sequenceDiagram", "participant Alice;", "A->>B: Clean message"
            )
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/statements.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 1)
        self.assertIn(SEMICOLON_CLASS, output)
        self.assertIn("participant Alice;", output)

    def test_an_entity_form_in_sequence_text_is_flagged_as_the_semicolon_class(self):
        content = markdown(
            mermaid_block("sequenceDiagram", "A->>B: use &lt; for less-than")
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/entities.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn(SEMICOLON_CLASS, output)
        self.assertNotIn(BARE_HASH_CLASS, output)
        self.assertIn("A->>B: use &lt; for less-than", output)

    def test_an_angle_bracket_token_in_a_sequence_message_fails_with_the_tag_class(
        self,
    ):
        content = markdown(
            mermaid_block("sequenceDiagram", "A->>B: see <issue> for details")
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/tags.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn(TAG_CLASS, output)
        self.assertIn("A->>B: see <issue> for details", output)
        self.assertIn("reword", output)

    def test_intentional_br_tokens_in_sequence_messages_pass(self):
        content = markdown(
            mermaid_block(
                "sequenceDiagram",
                "A->>B: merged<br/>verified",
                "A->>B: staged<br>verified",
            )
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/brs.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_the_entity_form_in_a_flowchart_label_passes(self):
        content = markdown(
            mermaid_block("flowchart LR", 'BOARD["Projects board #35;43"]')
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/entities.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_comment_lines_mentioning_hazards_pass(self):
        content = markdown(
            mermaid_block(
                '%% a bare "#43" breaks; use #35; instead',
                "flowchart LR",
                'A["Clean label"]',
            ),
            mermaid_block(
                "%% see <issue>; (#43) and #35; are unsafe here",
                "sequenceDiagram",
                "A->>B: Clean message",
            ),
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/comments.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_declared_residue_does_not_fire(self):
        content = markdown(
            mermaid_block(
                "flowchart LR",
                "subgraph board #43",
                "A[board #43]",
                "end",
                "A -->|board #43| B",
            )
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/residue.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_flowchart_blocks_carry_no_semicolon_class(self):
        content = markdown(
            mermaid_block(
                "flowchart LR",
                'A["line one; line two"]',
                'BOARD["Projects board #35;43"]',
            )
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", {"docs/semicolons.md": content})
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)


class FindingContractTest(unittest.TestCase):
    """Every finding carries the full contract of elements."""

    def test_every_contract_element_appears_in_a_single_finding_output(self):
        content = markdown(
            mermaid_block("flowchart LR", 'A["Clean"]'),
            mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE),
        )
        line = content.splitlines().index(FLOWCHART_BARE_HASH_LINE) + 1
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {"openspec/changes/scratch/design.md": content},
            )
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(fail_lines(output)), 1)
        self.assertIn("FAIL", output)
        self.assertIn("openspec/changes/scratch/design.md", output)
        self.assertRegex(output, r"\b2\b")  # the block index, 1-based per file
        self.assertRegex(output, rf"\b{line}\b")  # the absolute line number
        self.assertIn(FLOWCHART_BARE_HASH_LINE, output)  # the matched text
        self.assertIn(BARE_HASH_CLASS, output)  # the hazard class
        self.assertIn("#35;", output)  # the pasteable fix naming the remedy


class OutcomeTest(unittest.TestCase):
    """Exit codes, the PASS verdict's counts, and report-only behavior."""

    def test_exit_codes_are_1_with_a_finding_and_0_on_a_clean_corpus(self):
        failing = markdown(mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE))
        clean = markdown(mermaid_block("flowchart LR", 'A["Clean"]'))
        with scratch_dir() as tmp:
            bad = make_repo(Path(tmp) / "failing", {"README.md": failing})
            good = make_repo(Path(tmp) / "clean", {"README.md": clean})
            fail_code, _, _ = run_main_captured([], bad)
            pass_code, _, _ = run_main_captured([], good)
        self.assertEqual(fail_code, 1)
        self.assertEqual(pass_code, 0)

    def test_the_pass_verdict_names_the_scanned_and_unchecked_counts(self):
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "openspec/a.md": markdown(
                        mermaid_block("flowchart LR", 'A["Clean"]')
                    ),
                    "docs/b.md": markdown(
                        mermaid_block("flowchart LR", 'B["Clean"]'),
                        mermaid_block("pie", '"Slice": 60'),
                    ),
                    "README.md": markdown(
                        mermaid_block("sequenceDiagram", "A->>B: Clean message")
                    ),
                },
            )
            code, output = run_lint_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)
        self.assertRegex(output, r"\b4\b")  # the scanned block count
        self.assertRegex(output, r"\b1\b")  # the unchecked block count

    def test_the_lint_never_modifies_what_it_scans(self):
        content = markdown(
            mermaid_block("flowchart LR", FLOWCHART_BARE_HASH_LINE),
            mermaid_block("sequenceDiagram", "D->>D: Start; backfill the archive"),
        )
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                {
                    "docs/labels.md": content,
                    "README.md": markdown(
                        mermaid_block("flowchart LR", 'A["Clean"]')
                    ),
                },
            )
            names = ("docs/labels.md", "README.md")
            before = {name: (repo / name).read_bytes() for name in names}
            code, _ = run_lint_captured(repo)
            after = {name: (repo / name).read_bytes() for name in names}
        self.assertEqual(code, 1)
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
