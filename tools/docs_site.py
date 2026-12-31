"""Maintainer toolchain entry point for the HEP Metadex documentation site.

Stages ``docs/`` plus the four reference roots (``glossary/``, ``adr/``,
``openspec/specs/``, ``openspec/changes/archive/`` — the archive at the
canonical planning artifacts only) and the single-file in-site roots
``CONTRIBUTING.md`` and ``CHANGELOG.md`` at the repository root into a
scratch ``.site-src/`` tree,
the reference content mirroring repository paths under ``reference/``,
presentation-transforming every staged glossary page — the pages whose
repository path sits under the ``glossary/`` in-site root — into
alphabetized per-term H2 blocks ahead of the rewrite, and rewrites
every relative inline link by the two-tier rule over the transformed
text —
non-relative targets (scheme-absolute URLs, ``mailto:``, pure
``#fragment`` links, and ``/``-root-absolute paths) pass through
untouched, targets under the in-site reference roots resolve to the
staged ``reference/`` pages, ``docs/`` targets resolve to the staged
docs pages, and every other target — including trailing-slash
directory targets — becomes an absolute GitHub blob URL derived from
the ``repo_url`` setting of the committed ``zensical.toml`` — then
derives the generated nav sections in order — Contributing over the
staged single-file roots the section-title table names, then Reference
over the staged reference pages with the remaining single-file root
(``CHANGELOG.md``) riding inside as a direct entry after the
Specifications subsection — and drives Zensical against a derived
config whose nav carries the committed docs sections plus those
appended generated sections, so the strict build sees only pages,
links, and navigation it can resolve. The glossary presentation
transform, :func:`transform_glossary_page`, is a pure function over a
glossary page's Markdown that re-emits the page's four-column term
table as alphabetized per-term H2 blocks — the heading shape the
theme's on-page navigation lists — each block a two-column
Field/Content mini-table carrying the source row's Definition, Use
When, and Avoid cells verbatim; running ahead of the link rewrite, it
leaves the ``glossary/`` sources in the kit-mandated flat table while
the staged copy alone gains the heading entries.

Usage (from the repository root):

    uv run tools/docs_site.py build   # stage + `zensical build --strict`
    uv run tools/docs_site.py serve   # stage + `zensical serve`
"""

import argparse
import copy
import math
import posixpath
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

COMMITTED_CONFIG_NAME = "zensical.toml"
STAGING_DIR_NAME = ".site-src"
DERIVED_CONFIG_NAME = ".site-src.toml"
DERIVED_DOCS_DIR = ".site-src"
REPO_ROOT = Path(__file__).resolve().parent.parent

# An inline Markdown link: any target, plus an optional trailing
# #fragment. Every inline link matches — deciding which links are
# out-of-tree is the resolver's job (_resolve_link_target skips
# non-relative targets and maps the rest by the two-tier rule).
_OUT_OF_TREE_LINK = re.compile(r"\]\(([^)\s]+?)(#[^)\s]*)?\)")
# A link target that is not a repository-relative path: a scheme
# reference such as ``https://`` or ``mailto:`` (the scheme class
# cannot cross a ``/``, so a colon in a later path segment stays
# relative), a pure ``#fragment``, or a ``/``-root-absolute path.
_NON_RELATIVE_TARGET = re.compile(r"(?:[A-Za-z][A-Za-z0-9+.-]*:|#|/)")
# A fenced code block delimiter: ``` (optionally indented up to three
# spaces, optionally with an info string after the backticks).
_FENCE_LINE = re.compile(r"^\s{0,3}```")
# The glossary in-site root: the one root whose staged pages run
# through the glossary presentation transform ahead of the link
# rewrite (design D1). The trailing slash keeps the prefix from
# swallowing look-alike paths, exactly as the root entries below.
_GLOSSARY_ROOT = "glossary/"
# The repository roots whose content stages as site pages under
# reference/, mirroring repository paths (design D1). A link target
# resolved against the page's repository path lands on the staged-page
# tier under one of these roots, on the staged docs page under docs/,
# and on the GitHub tier anywhere else (design D3).
_IN_SITE_ROOTS = (
    _GLOSSARY_ROOT,
    "adr/",
    "openspec/specs/",
    "openspec/changes/archive/",
)
# Single-file in-site roots (design D1): repository files that stage as
# one site page each, mirroring their repository path under reference/.
# Directory entries prefix-match on their trailing slash; a file entry
# matches its exact repository path — a bare-filename prefix match
# would swallow look-alikes such as CONTRIBUTING.md.bak or
# CHANGELOG.md.bak.
_IN_SITE_FILES = ("CONTRIBUTING.md", "CHANGELOG.md")
_DOCS_ROOT = "docs/"
_REFERENCE_PREFIX = "reference/"
# Markdown companions that stay unstaged in every reference root (design
# D2): council notes and glossary-reference companions are process
# scaffolding, not evaluator-facing pages.
_UNSTAGED_REFERENCE_SUFFIXES = ("council.md", "glossary-reference.md")
# The backward-compatible rewrite entry point predates page-path
# parameterization; it serves docs pages, which all sit at the top of
# docs/, so their repository directory is always plain "docs".
_FLAT_DOCS_PAGE = "docs/index.md"
_ARCHIVE_REPO_DIR = "openspec/changes/archive"
_ARCHIVE_REPO_PREFIX = _ARCHIVE_REPO_DIR + "/"
# The nav sections the derived config appends after the committed
# docs-only nav (design D5): each staged reference root, in order, with
# its section title. Paths mirror the staged reference/ tree (design D1).
_REFERENCE_NAV_SECTIONS = (
    ("glossary", "Glossary"),
    ("adr", "ADRs"),
    ("openspec/specs", "Specifications"),
    (_ARCHIVE_REPO_DIR, "Change Archive"),
)
# The nav section title a staged single-file root derives in the
# generated nav (design D4) — the same configuration-carries-titles
# pattern as _REFERENCE_NAV_SECTIONS, keyed by the file root's
# repository path: a root earns a top-level section exactly when this
# table titles it. Each section lists one entry: the root's staged
# page, titled by the existing H1 rule. Roots the table leaves
# untitled place inside the Reference section instead, via the
# flat-entry table below.
_FILE_NAV_SECTION_TITLES = {"CONTRIBUTING.md": "Contributing"}
# Single-file in-site roots that place inside the Reference section
# as direct page entries (design D2): repo path -> the
# _REFERENCE_NAV_SECTIONS repo-prefix the entry follows.
_REFERENCE_FLAT_FILES = {"CHANGELOG.md": "openspec/specs"}
# The canonical archive artifacts (design D2) in their fixed nav order,
# with the label each takes when the page's first heading is not an H1.
_ARCHIVE_ARTIFACT_LABELS = {
    "proposal.md": "Proposal",
    "design.md": "Design",
    "adr.md": "ADR",
    "tasks.md": "Tasks",
}
# An ATX heading line: 1-6 hashes, a space, then the heading text.
_ATX_HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$")
# The glossary table's canonical header and separator rows (design
# D2): the format the kit's glossary skill mandates, so the glossary
# presentation transform locates a page's table by these exact rows —
# a deviant header or separator leaves the page table-less, which
# fails loudly as a format violation rather than being silently
# reinterpreted as a table.
_GLOSSARY_HEADER_ROW = "| Term | Definition | Use When | Avoid |"
_GLOSSARY_SEPARATOR_ROW = "| --- | --- | --- | --- |"


class DocsSiteError(Exception):
    """A user-facing failure: bad or missing config, missing inputs."""


def rewrite_out_of_tree_links(text: str, repo_url: str) -> tuple[str, int]:
    """Rewrite a docs page's out-of-tree links by the two-tier rule.

    Backward-compatible entry point for docs pages staged from the top
    of ``docs/``; code that knows a page's repository path should call
    :func:`rewrite_page_links` instead.
    """
    return rewrite_page_links(text, repo_url, _FLAT_DOCS_PAGE)


def rewrite_page_links(
    text: str, repo_url: str, page_repo_path: str
) -> tuple[str, int]:
    """Rewrite a staged page's relative links by the two-tier rule.

    Each relative link's target is resolved against the page's
    repository path and mapped (design D3): targets under the in-site
    roots resolve to ``reference/<repo-path>``, ``docs/`` targets
    resolve to the staged docs page, and anything else — including
    trailing-slash directory targets — becomes
    ``{repo_url}/blob/main/{path}``. Non-relative targets (scheme
    URLs, ``mailto:``, pure ``#fragment`` links, and ``/``-root-absolute
    paths) pass through untouched. Any ``#anchor`` fragment is kept on
    every tier, and a link whose staged geometry already resolves it to
    the mapped page passes through unchanged. Links inside fenced code
    blocks are example text, not navigation, and are left untouched.
    Returns the rewritten text and the number of links rewritten.
    """
    lines: list[str] = []
    rewritten = 0
    in_fence = False
    for line in text.splitlines(keepends=True):
        if _FENCE_LINE.match(line):
            in_fence = not in_fence
            lines.append(line)
            continue
        if in_fence:
            lines.append(line)
            continue
        new_line, count = _rewrite_line(line, page_repo_path, repo_url)
        rewritten += count
        lines.append(new_line)
    return "".join(lines), rewritten


def _rewrite_line(
    line: str, page_repo_path: str, repo_url: str
) -> tuple[str, int]:
    count = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal count
        target = _resolve_link_target(page_repo_path, match.group(1), repo_url)
        if target is None:
            return match.group(0)
        count += 1
        return f"]({target}{match.group(2) or ''})"

    return _OUT_OF_TREE_LINK.sub(replace, line), count


def _resolve_link_target(
    page_repo_path: str, target: str, repo_url: str
) -> str | None:
    """Map one relative link target to its staged or GitHub URL.

    Non-relative targets — scheme references such as ``https://`` and
    ``mailto:``, pure ``#fragment`` links, and ``/``-root-absolute
    paths — are not repository paths and return None, so the link
    passes through byte-identical. A relative target ending in ``/``
    is a directory, not a page: the site stages no directory index
    pages, so it lands on the GitHub tier with its trailing slash
    preserved. Every other target is resolved against the page's
    repository directory and mapped by the two-tier rule (design D3).
    Returns None when the staged tree's mirrored geometry already
    resolves ``target`` to the mapped page, so the link passes through
    byte-identical.
    """
    if _NON_RELATIVE_TARGET.match(target):
        return None
    repo_target = _resolve_relative_target(
        posixpath.dirname(page_repo_path), target
    )
    if target.endswith("/"):
        return repo_url.rstrip("/") + "/blob/main/" + repo_target + "/"
    if repo_target.startswith(_IN_SITE_ROOTS):
        staged_target = _REFERENCE_PREFIX + repo_target
    elif repo_target in _IN_SITE_FILES:
        staged_target = _staged_page_path(repo_target)
    elif repo_target.startswith(_DOCS_ROOT):
        staged_target = repo_target[len(_DOCS_ROOT) :]
    else:
        return repo_url.rstrip("/") + "/blob/main/" + repo_target
    staged_page_dir = posixpath.dirname(_staged_page_path(page_repo_path)) or "."
    relative = posixpath.relpath(staged_target, staged_page_dir)
    return relative if relative != target else None


def _resolve_relative_target(page_dir: str, target: str) -> str:
    """Resolve ``target`` against ``page_dir``, clamped at the repo root.

    ``..`` segments pop one directory but never climb above the
    repository root, so ``../../adr/x.md`` seen from ``docs/`` resolves
    to ``adr/x.md`` — the same absorption of parent prefixes the
    single-tier rule always applied.
    """
    parts = [part for part in page_dir.split("/") if part not in ("", ".")]
    for segment in target.split("/"):
        if segment == "..":
            if parts:
                parts.pop()
        elif segment not in ("", "."):
            parts.append(segment)
    return "/".join(parts)


def _staged_page_path(page_repo_path: str) -> str:
    """Return the staged path for a page's repository path (design D1).

    Docs pages stage at the staging root under their ``docs/``-relative
    path; staged reference pages mirror their repository path under
    ``reference/``.
    """
    if page_repo_path.startswith(_DOCS_ROOT):
        return page_repo_path[len(_DOCS_ROOT) :]
    return _REFERENCE_PREFIX + page_repo_path


def transform_glossary_page(text: str) -> str:
    """Transform a glossary page's term table into per-term blocks.

    A pure function over one glossary page's Markdown: the page's
    four-column term table — the ``| Term | Definition | Use When |
    Avoid |`` header row, its separator row, and the data rows that
    follow — is replaced by one H2 term block per data row (design
    D2/D5), sorted alphabetically by the normalized sort key (design
    D3), so every term becomes a linked entry in the theme's
    heading-driven on-page navigation while the ``glossary/`` sources
    keep the kit-mandated flat table. Every line outside the table
    span passes through verbatim, so the page's H1 stays first — the
    nav-title rule and the mirrored-geometry link passthrough both
    depend on it — and the page's own blank lines around the table
    supply the blocks' separation. The transform fails loudly, never
    guessing and never emitting a partial page (design D2/D4): a data
    row splitting to any cell count other than four (a raw pipe
    inside a cell reads as a fifth cell), a page carrying no
    four-column table at all, and two terms on the page sharing a
    normalized sort key each raise :class:`DocsSiteError` naming the
    offender. The duplicate check is per page (design D4) — this
    function only ever sees one page's text, so the same term on
    another glossary page is not this page's duplicate.
    """
    lines = text.splitlines(keepends=True)
    rows, start, end = _parse_glossary_table(lines)
    seen: dict[str, str] = {}
    for cells in rows:
        key = _glossary_term_key(cells[0])
        if key in seen:
            raise DocsSiteError(
                f"duplicate glossary term — {seen[key]} and {cells[0]} "
                "share one normalized sort key, so both would share one "
                "generated anchor"
            )
        seen[key] = cells[0]
    ordered = sorted(rows, key=lambda cells: _glossary_term_key(cells[0]))
    blocks = _emit_term_blocks(ordered)
    # The replaced span's last line carries the page's own terminator;
    # keeping it leaves anything after the table on its own line — and
    # leaves a page whose table ends without one ending the same way.
    last_line = lines[end - 1]
    terminator = last_line[len(last_line.rstrip("\r\n")) :]
    return "".join(lines[:start]) + blocks + terminator + "".join(lines[end:])


def _parse_glossary_table(
    lines: list[str],
) -> tuple[list[list[str]], int, int]:
    """Locate ``lines``' glossary table; return its rows and span bounds.

    The table is the canonical header row followed by the canonical
    separator row (design D2) — the format the kit's glossary skill
    mandates, so the parser locates it by those exact rows, modulo
    surrounding whitespace, rather than by loose shape-matching: a
    page carrying no such pair is a format violation and fails loudly
    instead of staging a table-less glossary. The data rows are the
    consecutive pipe-initial lines after the separator — the first
    other line ends the span, and every line outside it is the
    caller's verbatim passthrough. Each data row splits into stripped
    cells (:func:`_split_table_row`); a cell count other than four is
    malformed and fails loudly naming the row, which is also how a
    raw pipe inside a cell reads — as an extra cell. Returns the data
    rows and the half-open span ``[start, end)`` of lines the caller
    replaces.
    """
    header_index = None
    for index, line in enumerate(lines):
        if (
            line.strip() == _GLOSSARY_HEADER_ROW
            and index + 1 < len(lines)
            and lines[index + 1].strip() == _GLOSSARY_SEPARATOR_ROW
        ):
            header_index = index
            break
    if header_index is None:
        raise DocsSiteError(
            "no glossary term table found — a glossary page must carry "
            "the four-column term table the glossary skill mandates, "
            f"headed {_GLOSSARY_HEADER_ROW}"
        )
    rows: list[list[str]] = []
    end = header_index + 2
    while end < len(lines):
        row_text = lines[end].strip()
        if not row_text.startswith("|"):
            break
        cells = _split_table_row(row_text)
        if len(cells) != 4:
            raise DocsSiteError(
                "a glossary table data row must split into exactly four "
                f"cells — this row splits to {len(cells)}: {row_text}"
            )
        rows.append(cells)
        end += 1
    return rows, header_index, end


def _split_table_row(row_text: str) -> list[str]:
    """Split one stripped pipe-initial table row into its stripped cells.

    Pipe-table convention: a pipe at either boundary contributes an
    empty split that is dropped, and inner pipes separate the cells,
    each stripped to its text. A raw pipe inside a cell therefore
    splits as one more cell — the reading design D2 chooses over
    escaped-pipe support (the corpus carries no pipes in cells, and a
    pipe-bearing cell fails loudly as a malformed row rather than
    being silently reinterpreted).
    """
    cells = row_text.split("|")
    if row_text.startswith("|"):
        cells = cells[1:]
    if row_text.endswith("|"):
        cells = cells[:-1]
    return [cell.strip() for cell in cells]


def _glossary_term_key(term: str) -> str:
    """Return ``term``'s normalized sort key (design D3).

    The term cell is casefolded, hyphens map to spaces, and whitespace
    collapses to single spaces; the caller orders by plain code-point
    comparison of the key. The properties fall out: prefix ordering is
    automatic ("Kit release" before "Kit release gate"), hyphenated
    terms order dictionary-style rather than by punctuation code
    points ("Write-back" by "write back"), and the rule is
    deterministic and locale-free. The same key that orders the blocks
    also defines a duplicate (design D4): two terms sharing it would
    share one generated anchor, so the caller fails loudly instead.
    """
    return " ".join(term.casefold().replace("-", " ").split())


def _emit_term_blocks(rows: list[list[str]]) -> str:
    """Emit the sorted rows as one H2 term block per row (design D5).

    Each block is the term cell verbatim as an H2 heading — the top
    level under the page's H1, so the anchor derives from the term
    exactly as a reader expects — over a two-column Field/Content
    mini-table carrying Definition, Use When, and Avoid verbatim from
    the source row: a lookup block wants labeled fields, and tables
    are the corpus's native shape. Blocks separate by one blank line;
    the page's own blank lines around the replaced span supply the
    leading and trailing separation. The returned text carries no
    trailing line terminator — the caller keeps the one the replaced
    span's last line carried.
    """
    blocks: list[str] = []
    for term, definition, use_when, avoid in rows:
        blocks.append(
            f"## {term}\n"
            "\n"
            "| Field | Content |\n"
            "| --- | --- |\n"
            f"| Definition | {definition} |\n"
            f"| Use When | {use_when} |\n"
            f"| Avoid | {avoid} |"
        )
    return "\n\n".join(blocks)


def load_config(config_path: Path) -> dict:
    """Load the committed Zensical config, requiring ``[project] repo_url``.

    The ``repo_url`` setting is the single source for the out-of-tree link
    rewrite base, so a config without it cannot drive a site build.
    """
    if not config_path.is_file():
        raise DocsSiteError(
            f"{config_path} not found — the docs site build requires the "
            f"committed {COMMITTED_CONFIG_NAME}"
        )
    with open(config_path, "rb") as handle:
        config = tomllib.load(handle)
    if "repo_url" not in config.get("project", {}):
        raise DocsSiteError(
            f"{config_path} is missing the required [project] repo_url setting — "
            "out-of-tree link rewriting derives GitHub URLs from it"
        )
    return config


def derive_config_text(
    config: dict, generated_nav: list[dict] | None = None
) -> str:
    """Return a derived config whose ``docs_dir`` points at the staging tree.

    Every other setting passes through unchanged. The derived file lives at
    the repository root because ``docs_dir`` resolves relative to the config
    file and Zensical rejects ``docs_dir = "."``. ``generated_nav`` — the
    ordered sections :func:`derive_generated_nav` returns — is appended
    section by section after the committed nav's sections when the staged
    tree holds generated pages; None (or omitted) leaves the nav exactly
    as committed.
    """
    derived = copy.deepcopy(config)
    project = derived.setdefault("project", {})
    project["docs_dir"] = DERIVED_DOCS_DIR
    if generated_nav is not None:
        project.setdefault("nav", []).extend(generated_nav)
    return _emit_toml(derived)


_BARE_KEY = re.compile(r"[A-Za-z0-9_-]+")


def _emit_toml(data: dict) -> str:
    lines = ["# Generated by tools/docs_site.py — do not edit."]
    _emit_table(lines, data, ())
    return "\n".join(lines) + "\n"


def _emit_table(lines: list[str], table: dict, prefix: tuple[str, ...]) -> None:
    if prefix:
        if lines:
            lines.append("")
        lines.append("[" + ".".join(_toml_key(part) for part in prefix) + "]")
    for key, value in table.items():
        if not isinstance(value, dict):
            lines.append(f"{_toml_key(key)} = {_toml_value(value)}")
    for key, value in table.items():
        if isinstance(value, dict):
            _emit_table(lines, value, prefix + (key,))


def _toml_key(key: str) -> str:
    if _BARE_KEY.fullmatch(key):
        return key
    return _toml_string(key)


def _toml_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return _toml_string(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return _toml_float(value)
    if isinstance(value, list):
        return "[" + ", ".join(_toml_value(item) for item in value) + "]"
    if isinstance(value, dict):
        if not value:
            return "{}"
        return (
            "{ "
            + ", ".join(
                f"{_toml_key(key)} = {_toml_value(item)}" for key, item in value.items()
            )
            + " }"
        )
    raise DocsSiteError(f"cannot emit {type(value).__name__} as TOML")


def _toml_float(value: float) -> str:
    if math.isnan(value):
        return "nan"
    if math.isinf(value):
        return "inf" if value > 0 else "-inf"
    return repr(value)


def _toml_string(value: str) -> str:
    escaped = (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    return f'"{escaped}"'


def _is_glossary_page(repo_path: str) -> bool:
    """True when a staged page's repository path sits under ``glossary/``.

    The glossary presentation transform's input identification (design
    D1) is path-based, not content-based: a page is a glossary page
    because it stages from the glossary in-site root — the root the
    kit's glossary skill owns — so a future third glossary file
    auto-transforms while a four-column table under any other
    reference root never does.
    """
    return repo_path.startswith(_GLOSSARY_ROOT)


def _stage_markdown_page(
    source: Path, repo_path: str, target: Path, repo_url: str
) -> int:
    """Copy one Markdown page into the staged tree, rewriting its links.

    The page's repository path drives the two-tier resolution, so docs
    pages and reference pages share the rule (design D3). A glossary
    page — ``repo_path`` under the glossary in-site root — is first
    presentation-transformed (design D1): the transform re-emits the
    page's term table as per-term heading blocks, and the rewrite then
    runs over the transformed text, so its guarantees hold over
    exactly the text written to the staged tree. The source is never
    modified. Returns the number of links rewritten.
    """
    text = source.read_text(encoding="utf-8")
    if _is_glossary_page(repo_path):
        text = transform_glossary_page(text)
    staged, count = rewrite_page_links(text, repo_url, repo_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(staged, encoding="utf-8")
    return count


def stage_docs(docs_dir: Path, staging_dir: Path, repo_url: str) -> tuple[int, int]:
    """Stage the docs tree into ``staging_dir``, rewriting out-of-tree links.

    The staging directory is wiped and recreated on every run so staging
    is clean — the single wipe of a run; the reference staging lands in
    the same tree afterwards. Every file in the tree is copied; Markdown
    pages additionally get their out-of-tree links rewritten on the way
    through. Returns the number of pages staged and the number of links
    rewritten.
    """
    if not docs_dir.is_dir():
        raise DocsSiteError(f"docs directory not found: {docs_dir}")
    shutil.rmtree(staging_dir, ignore_errors=True)
    staging_dir.mkdir(parents=True)
    pages = 0
    rewritten = 0
    for source in sorted(path for path in docs_dir.rglob("*") if path.is_file()):
        target = staging_dir / source.relative_to(docs_dir)
        if source.suffix == ".md":
            repo_path = _DOCS_ROOT + source.relative_to(docs_dir).as_posix()
            rewritten += _stage_markdown_page(source, repo_path, target, repo_url)
            pages += 1
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    return pages, rewritten


def _stages_as_reference_page(name: str) -> bool:
    """True when a reference-root file stages as a site page (design D2).

    Markdown only, minus the council notes and glossary-reference
    companions — the exclusion is one filename rule, uniform across all
    four roots. Non-Markdown files (``.openspec.yaml`` stamps,
    ``.gitkeep``) never stage.
    """
    if not name.endswith(".md"):
        return False
    return not name.endswith(_UNSTAGED_REFERENCE_SUFFIXES)


def stage_reference_root(
    source_root: Path, repo_prefix: str, staging_dir: Path, repo_url: str
) -> tuple[int, int]:
    """Stage one reference root into ``staging_dir`` under ``reference/``.

    Pages mirror repository paths (design D1): a file at
    ``<source_root>/rest/of/path.md`` with ``repo_prefix`` equal to the
    root's repository path (for example ``openspec/changes/archive``)
    stages at ``<staging_dir>/reference/<repo_prefix>/rest/of/path.md``
    and has its escaping links rewritten from that repository path. Only
    files named by :func:`_stages_as_reference_page` stage. A missing
    ``source_root`` stages nothing: the real repository has all four
    roots, so partial fakes simply skip theirs. The staging directory is
    never wiped here — :func:`stage_docs` owns the once-per-run wipe.
    Returns the number of pages staged and the number of links rewritten.
    """
    if not source_root.is_dir():
        return 0, 0
    pages = 0
    rewritten = 0
    for source in sorted(path for path in source_root.rglob("*") if path.is_file()):
        if not _stages_as_reference_page(source.name):
            continue
        relative = source.relative_to(source_root).as_posix()
        repo_path = f"{repo_prefix}/{relative}"
        rewritten += _stage_markdown_page(
            source, repo_path, staging_dir / _staged_page_path(repo_path), repo_url
        )
        pages += 1
    return pages, rewritten


def stage_single_file_root(
    source: Path, repo_path: str, staging_dir: Path, repo_url: str
) -> tuple[int, int]:
    """Stage one single-file in-site root into ``staging_dir``.

    A repository-root Markdown file such as CONTRIBUTING.md (design D1)
    stages at ``<staging_dir>/<staged page path>`` — mirroring its
    repository path under ``reference/`` — with its links rewritten by
    the two-tier rule from that repository path, exactly as a directory
    root stages its pages. A missing source stages nothing: the real
    repository has the file, so a missing one simply skips, mirroring
    the missing-root behavior. The staging directory is never wiped
    here — :func:`stage_docs` owns the once-per-run wipe, and the
    source file is only ever read. Returns the number of pages staged
    and links rewritten.
    """
    if not source.is_file():
        return 0, 0
    rewritten = _stage_markdown_page(
        source, repo_path, staging_dir / _staged_page_path(repo_path), repo_url
    )
    return 1, rewritten


def stage_reference_content(
    source_roots: dict[str, Path], staging_dir: Path, repo_url: str
) -> tuple[int, int]:
    """Stage the reference roots into ``staging_dir`` under ``reference/``.

    ``source_roots`` maps each root's repository path (for example
    ``openspec/changes/archive``) to its source directory; roots whose
    directory is missing stage nothing. Pages and rewrites accumulate
    across roots for the run's summary. The staging directory is not
    wiped — :func:`stage_docs` owns the once-per-run wipe, and this
    driver lands the reference tree beside the staged docs pages.
    Returns the total number of pages staged and links rewritten.
    """
    pages = 0
    rewritten = 0
    for repo_prefix, source_root in source_roots.items():
        root_pages, root_rewritten = stage_reference_root(
            source_root, repo_prefix, staging_dir, repo_url
        )
        pages += root_pages
        rewritten += root_rewritten
    return pages, rewritten


def derive_reference_nav(staging_dir: Path) -> dict | None:
    """Derive the Reference nav section from the staged reference tree.

    Walks the staged ``reference/`` tree and returns the nav section the
    derived config appends after the committed docs-only nav (design
    D5): ``{"Reference": [Glossary, ADRs, Specifications, Change
    Archive]}``, every staged page a titled entry whose path is relative
    to the staging root. Single-file in-site roots named by
    _REFERENCE_FLAT_FILES (design D2) ride inside the list as direct
    page entries — ``{title: staged path}`` under the existing H1
    title rule, no subsection wrapper — placed immediately after the
    subsection their anchor names in _REFERENCE_NAV_SECTIONS: the
    anchor is matched by repository prefix, a table fact rather than a
    staging fact, so an entry keeps its position even when the anchor
    subsection staged no pages. Subsections with no staged pages are
    omitted, and when the list would be empty the function returns
    None so the caller appends nothing. Titles are deterministic — the
    page's first Markdown heading when it is an H1, ``"<Artifact> —
    <change-dir>"`` for canonical archive artifacts starting below an
    H1 — and so is the order: flat subsections sort by staged path,
    Change Archive groups sort by change directory with each group
    listing proposal, design, adr, tasks, then its remaining pages by
    staged path, and flat files sharing one anchor sort by repository
    path. Staged files are only read: titles live in the derived
    config, never in front-matter.
    """
    reference_dir = staging_dir / _REFERENCE_PREFIX
    if not reference_dir.is_dir():
        return None
    flat_files_by_anchor: dict[str, list[str]] = {}
    for repo_path, anchor in _REFERENCE_FLAT_FILES.items():
        flat_files_by_anchor.setdefault(anchor, []).append(repo_path)
    subsections = []
    for repo_prefix, section_title in _REFERENCE_NAV_SECTIONS:
        section_root = reference_dir / repo_prefix
        if section_root.is_dir():
            pages = sorted(section_root.rglob("*.md"), key=lambda path: path.as_posix())
            if pages:
                if repo_prefix == _ARCHIVE_REPO_DIR:
                    entries = _change_archive_entries(pages, staging_dir)
                else:
                    entries = [
                        _reference_page_entry(page, staging_dir) for page in pages
                    ]
                subsections.append({section_title: entries})
        # The anchor's position is a table fact, not a staging fact:
        # the flat entries follow it whether or not the subsection
        # staged.
        subsections.extend(
            _reference_flat_entries(
                flat_files_by_anchor.pop(repo_prefix, []), staging_dir
            )
        )
    # Flat files whose anchor names no table position emit after the
    # last subsection — defensive determinism; every anchor names one
    # today.
    for repo_paths in flat_files_by_anchor.values():
        subsections.extend(_reference_flat_entries(repo_paths, staging_dir))
    if not subsections:
        return None
    return {"Reference": subsections}


def _staged_nav_path(page: Path, staging_dir: Path) -> str:
    """The page's nav path, relative to the staging root."""
    return page.relative_to(staging_dir).as_posix()


def _reference_page_entry(page: Path, staging_dir: Path) -> dict:
    """One nav entry — ``{title: staged path}`` — for a staged page."""
    staged_path = _staged_nav_path(page, staging_dir)
    return {_reference_page_title(page, staged_path): staged_path}


def _reference_page_title(page: Path, staged_path: str) -> str:
    """The deterministic nav title for one staged reference page (design D5).

    The page's first Markdown heading wins when it is an H1 (glossary
    pages, ADRs, and specs all carry one); a canonical archive artifact
    whose first heading starts below an H1 falls back to its
    ``"<Artifact> — <change-dir-name>"`` label. A page with neither has
    no deterministic title, so the derivation fails loudly rather than
    publish a guessed entry.
    """
    title = _first_h1_title(page.read_text(encoding="utf-8"))
    if title is not None:
        return title
    label = _archive_artifact_label(staged_path)
    if label is not None:
        return label
    raise DocsSiteError(
        f"cannot derive a navigation title for {staged_path} — the page has "
        "no H1 heading and is not a canonical archive artifact"
    )


def _first_h1_title(text: str) -> str | None:
    """The page's first Markdown heading's text when it is an H1, else None.

    Heading-like lines inside fenced code blocks are code text, not
    headings, so fences are skipped exactly as the link rewriter skips
    them. The first heading decides: when it starts below an H1 the page
    has no H1 title, even if a ``#`` line appears later.
    """
    in_fence = False
    for line in text.splitlines():
        if _FENCE_LINE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = _ATX_HEADING.match(line)
        if match is None:
            continue
        if len(match.group(1)) == 1:
            return match.group(2).strip()
        return None
    return None


def _archive_artifact_label(staged_path: str) -> str | None:
    """The ``"<Artifact> — <change-dir>"`` label, or None outside the rule.

    Applies only to the canonical archive artifacts (design D2) sitting
    directly inside an archived change's directory.
    """
    repo_path = staged_path[len(_REFERENCE_PREFIX) :]
    if not repo_path.startswith(_ARCHIVE_REPO_PREFIX):
        return None
    change_dir, separator, remainder = repo_path[len(_ARCHIVE_REPO_PREFIX) :].partition(
        "/"
    )
    if not separator:
        return None
    label = _ARCHIVE_ARTIFACT_LABELS.get(remainder)
    if label is None:
        return None
    return f"{label} — {change_dir}"


def _change_archive_entries(pages: list[Path], staging_dir: Path) -> list[dict]:
    """The Change Archive subsection: one group per archived change.

    Groups sort by change-directory name; within a group the canonical
    artifacts come in proposal, design, adr, tasks order, then every
    other page (the spec deltas) by staged path — three nesting levels
    under Change Archive: section, change group, page entries.
    """
    groups: dict[str, list[tuple[int, Path]]] = {}
    for page in pages:
        staged_path = _staged_nav_path(page, staging_dir)
        repo_path = staged_path[len(_REFERENCE_PREFIX) :]
        change_dir, _, remainder = repo_path[len(_ARCHIVE_REPO_PREFIX) :].partition("/")
        rank = (
            tuple(_ARCHIVE_ARTIFACT_LABELS).index(remainder)
            if remainder in _ARCHIVE_ARTIFACT_LABELS
            else len(_ARCHIVE_ARTIFACT_LABELS)
        )
        groups.setdefault(change_dir, []).append((rank, page))
    entries = []
    for change_dir in sorted(groups):
        ordered = sorted(
            groups[change_dir], key=lambda item: (item[0], item[1].as_posix())
        )
        entries.append(
            {
                change_dir: [
                    _reference_page_entry(page, staging_dir) for _, page in ordered
                ]
            }
        )
    return entries


def _reference_flat_entries(repo_paths: list[str], staging_dir: Path) -> list[dict]:
    """The flat page entries one anchor position contributes (design D2).

    Each single-file in-site root listed in _REFERENCE_FLAT_FILES
    places inside the Reference list as a direct page entry —
    ``{title: staged path}`` under the existing H1 title rule, no
    subsection wrapper. A root whose page did not stage emits nothing;
    roots sharing one anchor sort by repository path.
    """
    entries = []
    for repo_path in sorted(repo_paths):
        page = staging_dir / _staged_page_path(repo_path)
        if not page.is_file():
            continue
        entries.append(_reference_page_entry(page, staging_dir))
    return entries


def derive_generated_nav(staging_dir: Path) -> list[dict] | None:
    """Derive the generated nav sections: Contributing, then Reference.

    Walks the staged tree and returns the generated sections in order
    (design D4): the Contributing section first — one section per
    staged single-file root the section-title table
    (_FILE_NAV_SECTION_TITLES) names, a root earning a top-level
    section exactly when the table titles it, each section's one entry
    titled by the existing H1 rule — then the Reference section
    :func:`derive_reference_nav` builds, with the remaining
    single-file roots (design D2) riding inside it as flat entries.
    A section with no staged pages is omitted, and when neither has
    any the derivation returns None so the caller appends nothing.
    """
    sections: list[dict] = []
    for repo_path in _FILE_NAV_SECTION_TITLES:
        page = staging_dir / _staged_page_path(repo_path)
        if not page.is_file():
            continue
        entry = _reference_page_entry(page, staging_dir)
        sections.append({_FILE_NAV_SECTION_TITLES[repo_path]: [entry]})
    reference_nav = derive_reference_nav(staging_dir)
    if reference_nav is not None:
        sections.append(reference_nav)
    return sections or None


def _resolve_zensical(repo_root: Path) -> str:
    """Locate the zensical executable (PATH first, then the project venv)."""
    executable = shutil.which("zensical")
    if executable:
        return executable
    venv_candidate = repo_root / ".venv" / "bin" / "zensical"
    if venv_candidate.is_file():
        return str(venv_candidate)
    raise DocsSiteError(
        "zensical not found — run via `uv run tools/docs_site.py ...` so the "
        "project environment (with the zensical dev dependency) is active"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tools/docs_site.py",
        description=(
            "Build or preview the documentation site from a staged copy of docs/ "
            "and the reference roots, with out-of-tree links resolved by the "
            "two-tier rule (staged reference pages or GitHub URLs)."
        ),
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser(
        "build",
        help="stage docs/, rewrite out-of-tree links, run a strict zensical build",
    )
    subcommands.add_parser(
        "serve",
        help="stage docs/, rewrite out-of-tree links, preview via zensical serve",
    )
    args = parser.parse_args(argv)

    try:
        config = load_config(REPO_ROOT / COMMITTED_CONFIG_NAME)
        project = config["project"]
        repo_url = project["repo_url"]
        docs_dir = REPO_ROOT / project.get("docs_dir", "docs")
        docs_pages, docs_rewritten = stage_docs(
            docs_dir, REPO_ROOT / STAGING_DIR_NAME, repo_url
        )
        reference_pages, reference_rewritten = stage_reference_content(
            {root.rstrip("/"): REPO_ROOT / root for root in _IN_SITE_ROOTS},
            REPO_ROOT / STAGING_DIR_NAME,
            repo_url,
        )
        for file_repo_path in _IN_SITE_FILES:
            file_pages, file_rewritten = stage_single_file_root(
                REPO_ROOT / file_repo_path,
                file_repo_path,
                REPO_ROOT / STAGING_DIR_NAME,
                repo_url,
            )
            reference_pages += file_pages
            reference_rewritten += file_rewritten
        generated_nav = derive_generated_nav(REPO_ROOT / STAGING_DIR_NAME)
        (REPO_ROOT / DERIVED_CONFIG_NAME).write_text(
            derive_config_text(config, generated_nav), encoding="utf-8"
        )
        zensical = _resolve_zensical(REPO_ROOT)
    except DocsSiteError as error:
        print(f"docs_site: {error}", file=sys.stderr)
        return 1

    links = docs_rewritten + reference_rewritten
    print(
        f"Staged {docs_pages} docs page{'s' if docs_pages != 1 else ''} and "
        f"{reference_pages} reference page{'s' if reference_pages != 1 else ''} "
        f"into {STAGING_DIR_NAME}/ with {links} "
        f"out-of-tree link{'s' if links != 1 else ''} rewritten."
    )

    command = [zensical, args.command]
    if args.command == "build":
        command.append("--strict")
    command += ["--config-file", DERIVED_CONFIG_NAME]
    return subprocess.call(command, cwd=REPO_ROOT)


if __name__ == "__main__":
    sys.exit(main())
