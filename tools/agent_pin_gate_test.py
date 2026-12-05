"""Unit tests for tools/agent_pin_gate.py — stdlib unittest only.

The gate is a pure working-tree scan — no git, no network — so every
test builds a scratch repository (a KIT-MANIFEST.yaml plus the agent
files under test) in the approved scratch area and runs the gate
against it; the real repository tree is never touched. Verdicts are
exercised through run_gate(); the loud manifest failures and the exit
codes go through main() so stderr and the return code are observed
exactly as CI sees them.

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
_MODULE_PATH = Path(__file__).resolve().parent / "agent_pin_gate.py"
_SPEC = importlib.util.spec_from_file_location("agent_pin_gate", _MODULE_PATH)
agent_pin_gate = importlib.util.module_from_spec(_SPEC)
sys.modules["agent_pin_gate"] = agent_pin_gate
_SPEC.loader.exec_module(agent_pin_gate)

AGENT_DIR = ".opencode/agent/"
DOCS_SECTION_PATH = "docs/harnesses/opencode.md"
DOCS_SECTION_TITLE = "What the Kit Guarantees"
# The approved scratch area for the scratch trees the suite builds.
SCRATCH_DIR = Path("/tmp/opencode")

# The shipped agent-file shape (.opencode/agent/adversarial-author.md
# lines 1-10): warning comments above a commented `# model:` placeholder.
SHIPPED_STYLE_AGENT = (
    "---\n"
    "description: Authors artifacts for adversarial-authoring.\n"
    "mode: subagent\n"
    "# Keep this model pin commented: a frontmatter pin overrides every adopter's\n"
    "# project-local opencode.json(c) configuration. See docs/harnesses/opencode.md.\n"
    "# model: opencode/big-pickle\n"
    "permission:\n"
    "  edit: allow\n"
    "  bash: deny\n"
    "---\n"
)

# An actively pinned agent file: an uncommented, unindented `model:` key
# with a non-empty value — the pin sits on line 4.
PINNED_AGENT = (
    "---\n"
    "description: A rogue agent with a live pin.\n"
    "mode: subagent\n"
    "model: opencode/big-pickle\n"
    "---\n"
    "\n"
    "You are a rogue.\n"
)
PIN_LINE = 4


def scratch_dir() -> tempfile.TemporaryDirectory:
    """A temporary directory under the approved scratch area."""
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=SCRATCH_DIR)


def make_repo(path: Path, entries: dict[str, str] | None = None) -> Path:
    """A scratch repository root whose manifest classifies the kit's agent
    directory kit-owned, unless ``entries`` overrides the paths: block."""
    repo = path
    repo.mkdir(parents=True)
    if entries is None:
        entries = {AGENT_DIR: "kit-owned"}
    manifest = ["kit: test\n", "paths:\n"]
    manifest += [f'  "{name}": {klass}\n' for name, klass in entries.items()]
    (repo / "KIT-MANIFEST.yaml").write_text("".join(manifest), encoding="utf-8")
    return repo


def write_agent(repo: Path, name: str, content: str) -> None:
    """Write a scratch agent file under the kit's agent directory."""
    target = repo / AGENT_DIR / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def run_gate_captured(repo: Path) -> tuple[int, str]:
    """Run the gate and return its exit code and captured stdout."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = agent_pin_gate.run_gate(repo)
    return code, out.getvalue()


def run_main_captured(repo: Path) -> tuple[int, str, str]:
    """Run main() against ``repo`` and return its code, stdout, and stderr."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            code = agent_pin_gate.main([str(repo)])
    return code, out.getvalue(), errors.getvalue()


class GatePassTest(unittest.TestCase):
    def test_passes_a_shipped_style_agent_file(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "adversarial-author.md", SHIPPED_STYLE_AGENT)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_ignores_a_model_mention_in_the_body_including_fenced_code_blocks(self):
        prose_agent = (
            "---\n"
            "description: Documents the model key in prose.\n"
            "---\n"
            "Pick a model per actor:\n"
            "\n"
            "```\n"
            "model: opencode/big-pickle\n"
            "```\n"
            "\n"
            "A later fence is markdown content, not frontmatter:\n"
            "\n"
            "---\n"
            "model: opencode/big-pickle\n"
            "---\n"
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "prose.md", prose_agent)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_ignores_a_nested_indented_model_key_in_frontmatter(self):
        nested_agent = (
            "---\n"
            "description: Carries a nested model key.\n"
            "permission:\n"
            "  model: opencode/big-pickle\n"
            "---\n"
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "nested.md", nested_agent)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_ignores_a_model_key_with_an_empty_value(self):
        empty_agent = (
            "---\n"
            "description: Carries an empty model key.\n"
            "model:\n"
            "model:   \n"
            "---\n"
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "empty.md", empty_agent)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_ignores_a_commented_model_placeholder_with_leading_whitespace(self):
        indented_comment_agent = (
            "---\n"
            "description: Comments may be indented.\n"
            "  # model: opencode/big-pickle\n"
            "---\n"
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "indented-comment.md", indented_comment_agent)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_passes_a_file_with_no_frontmatter_at_all(self):
        bare_agent = (
            "You are an agent with no frontmatter.\n"
            "\n"
            "model: opencode/big-pickle\n"
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "bare.md", bare_agent)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_passes_a_clean_agent_directory_naming_the_scanned_set(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "adversarial-author.md", SHIPPED_STYLE_AGENT)
            write_agent(repo, "adversarial-reviewer.md", SHIPPED_STYLE_AGENT)
            write_agent(repo, "bare.md", "No frontmatter, nothing to pin.\n")
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)
        self.assertIn("3 kit-owned agent files", output)
        self.assertIn(AGENT_DIR, output)

    def test_passes_a_kit_owned_but_absent_agent_directory_with_an_empty_scan(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)
        self.assertIn("0 kit-owned agent files", output)


class GateFailTest(unittest.TestCase):
    def test_fails_naming_the_offending_file_and_the_invariant_docs_section(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "rogue.md", PINNED_AGENT)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn("FAIL", output)
        self.assertIn(f"{AGENT_DIR}rogue.md:{PIN_LINE}", output)
        self.assertIn(DOCS_SECTION_PATH, output)
        self.assertIn(DOCS_SECTION_TITLE, output)

    def test_flags_a_pin_in_an_unterminated_frontmatter_block(self):
        unterminated_agent = (
            "---\n"
            "description: Never closes its frontmatter.\n"
            "model: opencode/big-pickle\n"
        )
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "unterminated.md", unterminated_agent)
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn("FAIL", output)
        self.assertIn(f"{AGENT_DIR}unterminated.md:3", output)

    def test_scans_the_agent_directory_the_manifest_classifies_kit_owned(self):
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo",
                entries={AGENT_DIR: "kit-owned", ".opencode/skills/": "cli-owned"},
            )
            write_agent(repo, "pinned.md", PINNED_AGENT)
            skills = repo / ".opencode/skills"
            skills.mkdir(parents=True)
            (skills / "pinned.md").write_text(PINNED_AGENT, encoding="utf-8")
            code, output = run_gate_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn(f"{AGENT_DIR}pinned.md", output)
        self.assertNotIn(".opencode/skills/pinned.md", output)


class ManifestErrorTest(unittest.TestCase):
    def test_fails_loudly_on_stderr_when_the_manifest_is_missing(self):
        with scratch_dir() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            code, _, errors = run_main_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn("agent_pin_gate:", errors)
        self.assertIn("KIT-MANIFEST.yaml", errors)

    def test_fails_loudly_when_the_manifest_has_no_readable_paths_entries(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", entries={})
            write_agent(repo, "rogue.md", PINNED_AGENT)
            code, _, errors = run_main_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn("agent_pin_gate:", errors)

    def test_fails_loudly_when_the_agent_directory_is_absent_from_the_paths_block(self):
        with scratch_dir() as tmp:
            repo = make_repo(
                Path(tmp) / "repo", entries={".agents/skills/": "kit-owned"}
            )
            write_agent(repo, "rogue.md", PINNED_AGENT)
            code, _, errors = run_main_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn("agent_pin_gate:", errors)
        self.assertIn(AGENT_DIR, errors)

    def test_fails_loudly_when_the_agent_directory_is_classified_differently(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo", entries={AGENT_DIR: "cli-owned"})
            write_agent(repo, "rogue.md", PINNED_AGENT)
            code, _, errors = run_main_captured(repo)
        self.assertEqual(code, 1)
        self.assertIn("agent_pin_gate:", errors)
        self.assertIn("cli-owned", errors)


class MainTest(unittest.TestCase):
    def test_main_returns_0_on_pass_and_1_on_fail(self):
        with scratch_dir() as tmp:
            root = Path(tmp)
            passing = make_repo(root / "passing")
            write_agent(passing, "clean.md", SHIPPED_STYLE_AGENT)
            failing = make_repo(root / "failing")
            write_agent(failing, "rogue.md", PINNED_AGENT)
            pass_code, _, _ = run_main_captured(passing)
            fail_code, _, _ = run_main_captured(failing)
        self.assertEqual(pass_code, 0)
        self.assertEqual(fail_code, 1)

    def test_runs_the_gate_against_the_current_working_directory_by_default(self):
        with scratch_dir() as tmp:
            repo = make_repo(Path(tmp) / "repo")
            write_agent(repo, "clean.md", SHIPPED_STYLE_AGENT)
            previous = Path.cwd()
            os.chdir(repo)
            try:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = agent_pin_gate.main([])
            finally:
                os.chdir(previous)
        self.assertEqual(code, 0)
        self.assertIn("PASS", out.getvalue())


if __name__ == "__main__":
    unittest.main()
