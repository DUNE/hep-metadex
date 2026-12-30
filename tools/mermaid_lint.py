"""Mermaid diagram lint for the repository's markdown corpus.

Authoring agents keep writing natural reference text into Mermaid
diagram lines, and GitHub renders Mermaid only at view time, so the
hazards surface as render errors after merge: a ``;`` terminates
whatever ``sequenceDiagram`` statement carries it (parse-breaking), a
bare ``#`` inside diagram text collides with the entity-form syntax
like ``#35;`` (fragile — the renderer eats the label at the ``#``),
and the HTML sanitizer silently swallows angle-bracketed ``<tag>``
tokens other than the intentional ``<br>``/``<br/>``. This lint is the
mechanical backstop behind the design-stage authoring rule: it
extracts every fenced ``mermaid`` block from the corpus markdown,
classifies each block by its kind line (the v1 taxonomy checks
``flowchart`` and ``sequenceDiagram`` only; any other kind counts as
unchecked in the summary, never a failure on its own), and applies the
three hazard classes to their declared regions. It is report-only —
it never writes to anything it scans — and stdlib-only.

Usage (from the repository root):

    uv run tools/mermaid_lint.py [paths ...]

With no arguments it scans the whole corpus: markdown under
``openspec/`` and ``docs/`` plus ``README.md``. With explicit
repo-relative paths it scans exactly those (a directory scans the
``.md`` files beneath it). A named path outside the corpus, or one
that does not exist, is a loud error — never a silent empty scan. The
exit code is 0 with a PASS verdict naming the scanned and unchecked
block counts, or 1 with one FAIL line per finding, each carrying the
file, the 1-based block index, the absolute line number, the matched
line text, the hazard class, and a pasteable per-class fix.
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# The corpus surfaces: markdown under these directories, plus the README.
CORPUS_DIRS = ("openspec", "docs")
README_NAME = "README.md"

# The v1 taxonomy: the only checked diagram kinds. Any other kind
# (``graph`` aliases included) is reported unchecked, never a failure.
FLOWCHART_KIND = "flowchart"
SEQUENCE_KIND = "sequenceDiagram"

# The hazard classes, as the verdict output prints them.
SEMICOLON_CLASS = "semicolon"
BARE_HASH_CLASS = "bare-hash"
TAG_CLASS = "tag"

# The pasteable per-class fixes. The flowchart-label remedy is the
# verified ``#35;`` entity; every sequence-text remedy is rewording —
# an entity's trailing ``;`` is itself the semicolon-class separator,
# so the entity form is never offered as a sequence remedy.
FLOWCHART_BARE_HASH_FIX = (
    'replace the bare # with the #35; entity (for example "board #43" '
    '→ "board #35;43")'
)
SEQUENCE_BARE_HASH_FIX = (
    'reword the message to drop the # (for example "(#35)" → "(no. 35)")'
)
SEQUENCE_SEMICOLON_FIX = (
    'reword the statement to drop the ";" — it terminates whatever '
    'statement carries it, and no entity substitute exists that does '
    'not itself carry ";"'
)
SEQUENCE_TAG_FIX = (
    "reword the message to plain text — the HTML sanitizer swallows "
    "angle-bracketed tokens; only <br> and <br/> are intentional"
)

# Quoted node-label text in the bracket-with-quoted-string shapes:
# ``["…"]``, ``("…")``, ``{"…"}``. Exactly one of the three capture
# groups is non-None per match.
_QUOTED_LABEL = re.compile(r'\["([^"]*)"\]|\("([^"]*)"\)|\{"([^"]*)"\}')
# A bare ``#``: one that is not part of an entity form, where the
# entity shape is ``#`` + a non-whitespace token + ``;`` (``#35;``).
_BARE_HASH = re.compile(r"#(?![^\s]*;)")
# An angle-bracketed ``<tag>``-like token; group(1) is the bracketed
# content, matched against the allowlist case-insensitively.
_TAG_TOKEN = re.compile(r"<([^<>\s]+)>")
_TAG_ALLOWLIST = frozenset({"br", "br/"})

_FENCE_OPEN = "```mermaid"
_FENCE_CLOSE = "```"


class MermaidLintError(Exception):
    """A user-facing failure: unreadable inputs or unscannable paths."""


@dataclass
class Block:
    """One extracted mermaid block.

    ``index`` is the 1-based per-file block number in document order;
    ``kind`` is the first token of the kind line, ``None`` when the
    block has no classifiable kind line; ``lines`` pairs each body
    line with its absolute 1-based line number in the file.
    """

    index: int
    kind: str | None
    lines: list[tuple[int, str]]


@dataclass
class Finding:
    """One hazard occurrence: where it sits, what it matched, its
    class, and its pasteable fix."""

    path: str
    block: int
    line: int
    text: str
    klass: str
    fix: str


def _is_comment(line: str) -> bool:
    """Whether a diagram line is a ``%%`` comment (after any indent)."""
    return line.lstrip().startswith("%%")


def block_kind(lines: list[tuple[int, str]]) -> str | None:
    """Return the diagram kind: the first token of the block's first
    non-blank, non-``%%`` line, or ``None`` when no such line exists."""
    for _number, text in lines:
        stripped = text.strip()
        if not stripped or _is_comment(stripped):
            continue
        return stripped.split()[0]
    return None


def extract_blocks(lines: list[str]) -> list[Block]:
    """Extract the fenced mermaid blocks of one markdown file.

    A block opens at a `` ```mermaid `` fence line and closes at the
    next `` ``` `` fence, or at end of file when unterminated. Each
    block carries its 1-based per-file index and its body lines with
    absolute 1-based line numbers. Non-mermaid fences do not disturb
    extraction: they are never openers, so scanning simply continues
    to the next mermaid fence.
    """
    blocks: list[Block] = []
    total = len(lines)
    i = 0
    while i < total:
        if lines[i].strip() != _FENCE_OPEN:
            i += 1
            continue
        body_start = i + 1
        end = body_start
        while end < total and lines[end].strip() != _FENCE_CLOSE:
            end += 1
        body = [(number + 1, lines[number]) for number in range(body_start, end)]
        blocks.append(Block(len(blocks) + 1, block_kind(body), body))
        i = end + 1
    return blocks


def flowchart_findings(path: str, block: Block) -> list[Finding]:
    """Return the bare-``#`` findings of a ``flowchart`` block.

    The checked region is quoted node-label text — the ``["…"]``,
    ``("…")``, and ``{"…"}`` bracket-with-quoted-string shapes —
    where a ``#`` that is not already part of an entity form
    (``#…;``) fires. Edge labels, subgraph titles, and unquoted label
    text are declared v1 residue and never fire; a ``;`` in a
    flowchart label is not a hazard.
    """
    findings: list[Finding] = []
    for number, text in block.lines:
        if _is_comment(text):
            continue
        for match in _QUOTED_LABEL.finditer(text):
            label = next(group for group in match.groups() if group is not None)
            if _BARE_HASH.search(label) is not None:
                findings.append(
                    Finding(
                        path,
                        block.index,
                        number,
                        text,
                        BARE_HASH_CLASS,
                        FLOWCHART_BARE_HASH_FIX,
                    )
                )
                break
    return findings


def sequence_findings(path: str, block: Block) -> list[Finding]:
    """Return the findings of a ``sequenceDiagram`` block.

    The semicolon class covers every non-comment statement line: any
    line carrying ``;`` fires, so entity forms (``&lt;``, ``#35;``)
    inside sequence text are findings of this class, not exemptions.
    The bare-``#`` and ``<tag>`` classes cover the colon-bearing
    message lines — arrow messages, dashed messages, and ``Note``
    lines alike — with ``<br>``/``<br/>`` the only tag allowlist.
    """
    findings: list[Finding] = []
    for number, text in block.lines:
        if _is_comment(text):
            continue
        if ";" in text:
            findings.append(
                Finding(
                    path,
                    block.index,
                    number,
                    text,
                    SEMICOLON_CLASS,
                    SEQUENCE_SEMICOLON_FIX,
                )
            )
        if ":" not in text:
            continue
        if _BARE_HASH.search(text) is not None:
            findings.append(
                Finding(
                    path,
                    block.index,
                    number,
                    text,
                    BARE_HASH_CLASS,
                    SEQUENCE_BARE_HASH_FIX,
                )
            )
        for match in _TAG_TOKEN.finditer(text):
            if match.group(1).lower() not in _TAG_ALLOWLIST:
                findings.append(
                    Finding(
                        path,
                        block.index,
                        number,
                        text,
                        TAG_CLASS,
                        SEQUENCE_TAG_FIX,
                    )
                )
                break
    return findings


def scan_file(root: Path, path: Path) -> tuple[list[Finding], int, int]:
    """Scan one markdown file: its findings, block count, and
    unchecked-block count. An unreadable file is a loud failure."""
    display = path.relative_to(root).as_posix()
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise MermaidLintError(
            f"cannot read corpus file {display}: {error}"
        ) from error
    findings: list[Finding] = []
    unchecked = 0
    blocks = extract_blocks(text.splitlines())
    for block in blocks:
        if block.kind == FLOWCHART_KIND:
            findings.extend(flowchart_findings(display, block))
        elif block.kind == SEQUENCE_KIND:
            findings.extend(sequence_findings(display, block))
        else:
            unchecked += 1
    return findings, len(blocks), unchecked


def corpus_files(root: Path) -> list[Path]:
    """Return the default corpus: sorted markdown under each corpus
    directory, then ``README.md``. Absent surfaces are simply empty."""
    files: list[Path] = []
    for name in CORPUS_DIRS:
        directory = root / name
        if not directory.is_dir():
            continue
        files.extend(sorted(p for p in directory.rglob("*.md") if p.is_file()))
    readme = root / README_NAME
    if readme.is_file():
        files.append(readme)
    return files


def _ensure_in_corpus(root: Path, resolved: Path, raw: Path) -> None:
    """Fail loudly unless ``resolved`` is ``README.md`` or sits under a
    corpus directory — a named path outside the corpus is an error,
    never a silent empty scan."""
    if resolved == root / README_NAME:
        return
    for name in CORPUS_DIRS:
        if resolved.is_relative_to(root / name):
            return
    raise MermaidLintError(
        f"{raw} is outside the lint corpus (openspec/, docs/, README.md) "
        "— a named path must resolve inside the corpus"
    )


def named_files(root: Path, paths: list[Path]) -> list[Path]:
    """Resolve explicit paths against the repository root, loudly.

    Each named path must resolve inside the corpus surfaces and must
    exist; a directory scans the ``.md`` files beneath it, a file must
    be markdown. Anything else is a loud error naming the path.
    """
    files: list[Path] = []
    seen: set[Path] = set()
    for raw in paths:
        resolved = (root / raw).resolve()
        _ensure_in_corpus(root, resolved, raw)
        if not resolved.exists():
            raise MermaidLintError(
                f"{raw} does not exist — the lint refuses a silent empty "
                "scan; name an existing corpus path or run with no paths "
                "for the whole corpus"
            )
        if resolved.is_dir():
            candidates = sorted(
                p for p in resolved.rglob("*.md") if p.is_file()
            )
        elif resolved.is_file():
            if resolved.suffix != ".md":
                raise MermaidLintError(
                    f"{raw} is not a markdown file — the corpus is .md only"
                )
            candidates = [resolved]
        else:
            raise MermaidLintError(f"{raw} is neither a file nor a directory")
        for path in candidates:
            if path in seen:
                continue
            seen.add(path)
            files.append(path)
    return files


def run_lint(repo: Path, paths: list[Path] | None = None) -> int:
    """Run the lint against ``repo``'s corpus, or exactly ``paths``.

    ``paths`` are repo-relative files or directories; omitted or empty
    means the whole default corpus. Prints the verdict on stdout and
    returns the exit code: 0 with a PASS verdict naming the scanned
    and unchecked block counts, 1 with one FAIL line per finding.
    Report-only: nothing scanned is ever modified.
    """
    root = repo.resolve()
    files = named_files(root, list(paths)) if paths else corpus_files(root)
    findings: list[Finding] = []
    scanned = 0
    unchecked = 0
    for path in files:
        found, blocks, skipped = scan_file(root, path)
        findings.extend(found)
        scanned += blocks
        unchecked += skipped
    if findings:
        for finding in findings:
            print(
                f"FAIL: {finding.path} block {finding.block} line "
                f"{finding.line} {finding.klass}: {finding.text} — "
                f"fix: {finding.fix}"
            )
        return 1
    plural = "s" if scanned != 1 else ""
    print(
        f"PASS: mermaid lint — {scanned} block{plural} scanned, "
        f"{unchecked} unchecked (a kind outside the "
        f"{FLOWCHART_KIND}/{SEQUENCE_KIND} taxonomy)"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tools/mermaid_lint.py",
        description=(
            "Mermaid diagram lint for the markdown corpus: refuse "
            "parse-breaking semicolons, bare # characters, and "
            "angle-bracketed <tag> tokens in flowchart and "
            "sequenceDiagram blocks."
        ),
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        default=[],
        help=(
            "repo-relative markdown files or directories to scan "
            "(default: the whole corpus — openspec/, docs/, README.md)"
        ),
    )
    args = parser.parse_args(argv)
    try:
        return run_lint(Path.cwd(), args.paths)
    except MermaidLintError as error:
        print(f"mermaid_lint: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
