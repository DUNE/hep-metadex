"""Working-tree gate for active model pins in kit-owned agent files.

ADR-0015's invariant: kit-owned agent files ship unpinned — an active
``model:`` frontmatter pin overrides every adopter's project-local
``opencode.json(c)`` model configuration, so the kit's agent files keep
only a commented ``# model:`` placeholder. This gate enforces that
invariant mechanically on the working tree: it reads kit ownership from
the ``KIT-MANIFEST.yaml`` ``paths:`` block (the single copy-list source,
failing loudly when the agent directory is not classified kit-owned),
scans every regular file under the kit-owned ``.opencode/agent/``
directory, and fails when any file carries an active pin in its leading
YAML frontmatter block — an uncommented, unindented ``model:`` key with
a non-empty value. On failure it names the offending files and prints a
pasteable fix.

Usage (from the repository root):

    uv run tools/agent_pin_gate.py
"""

import argparse
import re
import sys
from pathlib import Path

MANIFEST_NAME = "KIT-MANIFEST.yaml"
AGENT_DIR = ".opencode/agent/"
KIT_OWNED_CLASS = "kit-owned"

UNPINNED_INVARIANT = (
    "Kit-owned agent files ship unpinned: an active model: frontmatter pin "
    "overrides every adopter's project-local opencode.json(c) model "
    "configuration."
)
PIN_FIX = (
    "Fix: keep the placeholder `# model:` line commented and route per-actor "
    "models through project-local `opencode.json(c)` (`agents.<id>.model`) — "
    'see docs/harnesses/opencode.md § "What the Kit Guarantees".'
)

# An indented, quoted entry of a `paths:` block: `".opencode/agent/": kit-owned`.
_QUOTED_PATH_ENTRY = re.compile(r'^\s+"([^"]+)"\s*:\s*(\S+)')
# An active pin: an uncommented, unindented `model:` key with a value.
_ACTIVE_PIN = re.compile(r"^model:\s*\S+")


class AgentPinGateError(Exception):
    """A user-facing failure: unreadable inputs or an unmanaged agent dir."""


def load_kit_paths(manifest_path: Path) -> dict[str, str]:
    """Return the manifest's quoted ``paths:`` entries as a class map.

    Collection starts at the top-level ``paths:`` key and stops at the
    next top-level key — the same quoted-key extraction
    ``kit_release_gate.load_kit_paths`` implements, extended to keep
    each entry's ownership class. A manifest with no readable entries is
    an error — the gate fails loudly rather than silently treating every
    path as non-kit.
    """
    if not manifest_path.is_file():
        raise AgentPinGateError(
            f"kit manifest not found: {manifest_path} — the gate needs the "
            "paths: copy-list to decide kit ownership"
        )
    entries: dict[str, str] = {}
    in_paths_block = False
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            in_paths_block = line.split(":", 1)[0].strip() == "paths"
            continue
        if not in_paths_block:
            continue
        entry = _QUOTED_PATH_ENTRY.match(line)
        if entry is None:
            raise AgentPinGateError(
                f"cannot read a paths: entry in {manifest_path}: "
                f"{line.strip()!r}"
            )
        entries[entry.group(1)] = entry.group(2)
    if not entries:
        raise AgentPinGateError(
            f"{manifest_path} has no readable paths: entries — the gate "
            "cannot decide kit ownership without the copy-list"
        )
    return entries


def kit_owned_agent_dir(repo: Path) -> Path:
    """Return the repository's kit-owned agent directory, failing loudly.

    The manifest is the single source of kit ownership: ``AGENT_DIR``
    must appear in its ``paths:`` block classified kit-owned. A missing
    entry or a different class is a loud failure — the gate never
    silently treats the agent files as unmanaged.
    """
    entries = load_kit_paths(repo / MANIFEST_NAME)
    klass = entries.get(AGENT_DIR)
    if klass is None:
        raise AgentPinGateError(
            f"{MANIFEST_NAME} does not classify {AGENT_DIR} as kit-owned "
            "(absent from the paths: block) — the gate refuses to guess "
            "whether the agent files are kit-managed"
        )
    if klass != KIT_OWNED_CLASS:
        raise AgentPinGateError(
            f"{MANIFEST_NAME} classifies {AGENT_DIR} as {klass!r}, not "
            f"{KIT_OWNED_CLASS!r} — the gate refuses to guess whether the "
            "agent files are kit-managed"
        )
    return repo / AGENT_DIR


def active_pin_line(text: str) -> int | None:
    """Return the 1-based line number of the first active pin, if any.

    Only the file's leading frontmatter block counts: it starts with a
    ``---`` line at the very top of the file and ends at the next ``---``
    fence, or at end of file when unterminated. Inside that block an
    active pin is an uncommented, unindented ``model:`` key with a
    non-empty value — exactly the shape OpenCode reads. Files not
    starting with ``---`` have no frontmatter and cannot trip.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for number, line in enumerate(lines[1:], start=2):
        if line.strip() == "---":
            return None
        if _ACTIVE_PIN.match(line):
            return number
    return None


def scan_agent_dir(agent_dir: Path) -> tuple[list[tuple[str, int]], int]:
    """Return the actively pinned files and the count of files scanned.

    Every regular file under ``agent_dir`` is scanned, in sorted order
    so the failure output is deterministic. An unreadable file is a loud
    failure, never a silent skip. A directory absent from the tree is an
    empty scan.
    """
    pinned: list[tuple[str, int]] = []
    scanned = 0
    if not agent_dir.is_dir():
        return pinned, scanned
    for path in sorted(agent_dir.rglob("*")):
        if not path.is_file():
            continue
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise AgentPinGateError(
                f"cannot read kit-owned agent file {path}: {error}"
            ) from error
        number = active_pin_line(text)
        if number is not None:
            display = AGENT_DIR + path.relative_to(agent_dir).as_posix()
            pinned.append((display, number))
    return pinned, scanned


def run_gate(repo: Path) -> int:
    """Run the gate against ``repo``'s working tree.

    Prints the verdict on stdout and returns the exit code: 0 when no
    kit-owned agent file carries an active model pin, 1 with the
    offending files and a pasteable fix otherwise.
    """
    agent_dir = kit_owned_agent_dir(repo)
    pinned, scanned = scan_agent_dir(agent_dir)
    if not pinned:
        plural = "s" if scanned != 1 else ""
        print(
            f"PASS: no active model pins in {scanned} kit-owned agent "
            f"file{plural} under {AGENT_DIR}."
        )
        return 0
    for display, number in pinned:
        print(f"FAIL: {display}:{number}: active model pin in frontmatter.")
    print(UNPINNED_INVARIANT)
    print(PIN_FIX)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tools/agent_pin_gate.py",
        description=(
            "Working-tree gate for kit-owned agent files: refuse any "
            "active model: frontmatter pin — kit-owned agents ship unpinned."
        ),
    )
    parser.add_argument(
        "repo",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="repository root to scan (default: the current working directory)",
    )
    args = parser.parse_args(argv)
    try:
        return run_gate(args.repo)
    except AgentPinGateError as error:
        print(f"agent_pin_gate: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
