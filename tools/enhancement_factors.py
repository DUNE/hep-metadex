"""Per-change enhancement factors: the measurement's compute core.

OpenSpec change add-enhancement-factor-measurement (#91) measures, per
change, how much the workflow's agent assistance enhances delivery: the
maintainer's unassisted baseline estimate — pinned in the issue body as
``**Estimate:** N days unassisted`` — divided by working-day durations
between lifecycle timestamps, with the resulting factors written to the
GitHub Projects board by repo-local automation. Design decision 3
(ADR-0006's agent_pin_gate.py toolchain pattern) shapes this tool as pure
compute functions over a thin GraphQL I/O layer behind three CLI modes,
so the measurement stays deterministic and unit-testable without
network; every anticipated failure is advisory — a ``::warning``
annotation and a green exit — never a gate.

Usage (from the repository root, or as the workflows invoke it with
``python3`` and the runner's preinstalled interpreter):

    uv run tools/enhancement_factors.py start \\
        --ref refs/heads/42-add-data-catalog \\
        --timestamp 2026-12-23T10:00:00Z
    uv run tools/enhancement_factors.py compute --issue 42
    uv run tools/enhancement_factors.py sweep
"""

import argparse
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import NamedTuple

# The estimate's sanity bounds, in days: the rubric's quarter-day floor
# and a ceiling that keeps absurd labels out of the yardstick.
ESTIMATE_FLOOR_DAYS = 0.25
ESTIMATE_MAX_DAYS = 100
# A same-day span measures 0.25 days so downstream factors never divide
# by zero (matching the rubric's quarter-day steps).
DURATION_FLOOR_DAYS = 0.25
# Written factor values cap at 16 — one doubling above the top band edge
# — so a pathological outlier cannot distort board averages while the
# band still reads "8x+".
FACTOR_CAP = 16.0
# The board's Factor band single-select options, in ascending order.
FACTOR_BANDS = ("<1x", "1-2x", "2-4x", "4-8x", "8x+")

# The pinned estimate label: bold `**Estimate:**`, a decimal number, the
# literal words `days unassisted` — exact and case-sensitive.
_ESTIMATE_LABEL = re.compile(r"\*\*Estimate:\*\* (\d+(?:\.\d+)?) days unassisted")

# The pinned issue-branch shape: a leading issue number, a hyphen, a
# slug of lowercase alphanumerics and hyphens. The negative lookahead
# excludes the apply phase's `<issue>-apply-<change>` branches — those
# are the implementation PR's head, not the change's issue branch.
_ISSUE_BRANCH = re.compile(r"^([0-9]+)-(?!apply-)[a-z0-9][a-z0-9-]*$")


def parse_estimate(body: str) -> tuple[float | None, str]:
    """Return the issue body's unassisted estimate in days, or the skip sentinel.

    The label format is pinned: ``**Estimate:** N days unassisted`` —
    bold markers and wording exact, and the first match in the body
    wins. The number must be a decimal in 0.25 steps within
    ``[ESTIMATE_FLOOR_DAYS, ESTIMATE_MAX_DAYS]``. A body whose label
    passes yields ``(value, "")``. Any other body — absent or non-bold
    label, a value out of bounds or off the quarter-day steps — is the
    documented skip case, not an exception: it yields ``(None, reason)``
    with a short human-readable reason for the advisory annotation.
    """
    match = _ESTIMATE_LABEL.search(body)
    if match is None:
        return (
            None,
            "no estimate label: expected the pinned "
            "`**Estimate:** N days unassisted` format",
        )
    value = float(match.group(1))
    if value < ESTIMATE_FLOOR_DAYS or value > ESTIMATE_MAX_DAYS:
        return (
            None,
            f"estimate {match.group(1)} is outside the sanity bounds "
            f"[{ESTIMATE_FLOOR_DAYS}, {ESTIMATE_MAX_DAYS}] days",
        )
    # Quarter-day steps: quarters are exactly representable in binary
    # floating point, so `value * 4` is an exact whole number iff the
    # estimate falls on a 0.25 step.
    if value * 4 != int(value * 4):
        return (
            None,
            f"estimate {match.group(1)} is not a quarter-day multiple "
            "(0.25-day steps)",
        )
    return (value, "")


def working_days(start: datetime.date, end: datetime.date) -> float:
    """Count the Monday–Friday dates in the half-open span ``[start, end)``.

    Elapsed working days: a same-day span counts 0.0, Friday→Monday is
    1.0 (only Friday counts), and weekend dates contribute nothing. A
    reversed span (``end`` before ``start``) is a caller bug and raises
    ValueError.
    """
    if end < start:
        raise ValueError(f"reversed span: start {start} is after end {end}")
    count = 0
    current = start
    while current < end:
        if current.weekday() < 5:  # Monday=0 … Friday=4
            count += 1
        current += datetime.timedelta(days=1)
    return float(count)


def duration_days(start: datetime.date, end: datetime.date) -> float:
    """Return elapsed working days floored at ``DURATION_FLOOR_DAYS``.

    A same-day span measures 0.25 days — the floor keeps same-day
    changes from dividing by zero downstream.
    """
    return max(DURATION_FLOOR_DAYS, working_days(start, end))


def utc_date(timestamp: str) -> datetime.date:
    """Reduce an ISO-8601 timestamp to its UTC calendar date.

    Accepts ``Z`` suffixes and numeric UTC offsets. Unparseable input
    is a caller bug, not an advisory skip, and raises ValueError.
    """
    return datetime.datetime.fromisoformat(timestamp).astimezone(
        datetime.timezone.utc
    ).date()


def apply_cap(value: float) -> float:
    """Cap a factor at ``FACTOR_CAP``; values at or below pass through."""
    return min(value, FACTOR_CAP)


def factor_band(value: float) -> str:
    """Map a (already capped) factor to its ``FACTOR_BANDS`` option.

    The half-open band edges are 1, 2, 4, and 8; a capped 16.0 lands in
    ``"8x+"``.
    """
    if value < 1:
        return FACTOR_BANDS[0]
    if value < 2:
        return FACTOR_BANDS[1]
    if value < 4:
        return FACTOR_BANDS[2]
    if value < 8:
        return FACTOR_BANDS[3]
    return FACTOR_BANDS[4]


def rounded(value: float) -> float:
    """Round to two decimals — the stored precision.

    Callers round before capping and banding so the board's number,
    cap, and band always agree.
    """
    return round(value, 2)


class PullRequest(NamedTuple):
    """A pull request's board-relevant fields, as the GraphQL layer reads them.

    Timestamps stay ISO-8601 strings so the record is a plain data
    carrier; the derivation core reduces them via ``utc_date``.
    ``merged_at`` is None for a PR that closed unmerged (and is kept
    optional even on merged PRs so a thin I/O layer cannot crash the
    derivations by omitting it).
    """

    number: int
    head_ref: str
    created_at: str
    merged_at: str | None
    merged: bool


def select_impl_pr(prs, issue_number: int) -> PullRequest | None:
    """Return the change's implementation PR: the earliest-opened merged apply PR.

    The implementation PR's head branch is the apply phase's
    ``<issue>-apply-<change>`` branch; the planning PR (head
    ``<issue>-<change>``) is never a lifecycle boundary. An apply PR
    that closed unmerged never measures, so only merged apply PRs are
    candidates, and the earliest opened among them wins. Returns None
    when no apply PR merged.
    """
    prefix = f"{issue_number}-apply-"
    candidates = [
        pr for pr in prs if pr.head_ref.startswith(prefix) and pr.merged
    ]
    if not candidates:
        return None
    # Parse before ordering: ISO-8601 strings with differing offsets do
    # not sort lexicographically, aware datetimes do.
    return min(
        candidates,
        key=lambda pr: datetime.datetime.fromisoformat(pr.created_at),
    )


def is_not_planned(state_reason: str | None) -> bool:
    """True iff the issue closed with the ``not_planned`` reason.

    The compute mode's skip predicate: an issue closed as not planned
    was never delivered with the assistance being measured, so its
    factor fields are advisory-skipped rather than written.
    """
    return state_reason == "not_planned"


def derive_metrics(
    estimate: float,
    start: datetime.date,
    impl_pr: PullRequest | None,
    closed: datetime.date,
) -> dict[str, float | str | None]:
    """Derive one closed change's five board values.

    Each metric resolves independently: a missing implementation PR
    (or merge timestamp) nulls only the impl-side fields — the
    delivery factor always measures. Factors round to the stored
    two-decimal precision before capping and banding, so the board's
    number, cap, and band always agree; review latency stays raw
    working days, never capped and never banded.
    """
    if impl_pr is None:
        impl_factor = None
    else:
        impl_factor = apply_cap(
            rounded(
                estimate / duration_days(start, utc_date(impl_pr.created_at))
            )
        )
    delivery_factor = apply_cap(
        rounded(estimate / duration_days(start, closed))
    )
    if impl_pr is None or impl_pr.merged_at is None:
        review_latency = None
    else:
        review_latency = rounded(
            duration_days(
                utc_date(impl_pr.created_at), utc_date(impl_pr.merged_at)
            )
        )
    band = None if impl_factor is None else factor_band(impl_factor)
    return {
        "estimate_days": estimate,
        "impl_factor": impl_factor,
        "delivery_factor": delivery_factor,
        "review_latency": review_latency,
        "factor_band": band,
    }


def classify_ref(ref: str) -> int | None:
    """Classify a pushed ref as a change's issue branch, or None.

    Accepts a full ref (``refs/heads/42-add-data-catalog``) or a bare
    branch name: an optional ``refs/heads/`` prefix is stripped, then
    only the pinned issue-branch shape classifies — a leading issue
    number and a lowercase alphanumeric slug. The apply phase's
    branches are excluded by the pattern's negative lookahead: pushes
    to ``<issue>-apply-<change>`` are implementation work and never
    record a Start.
    """
    branch = ref.removeprefix("refs/heads/")
    match = _ISSUE_BRANCH.match(branch)
    if match is None:
        return None
    return int(match.group(1))


def classify_push(
    ref: str, head_commit_timestamp: str
) -> tuple[int, datetime.date] | None:
    """The start mode's pure core: classify a push into its Start record.

    Returns None when the pushed ref is not a change's issue branch —
    the caller then records nothing. Otherwise the pair is the branch's
    issue number and the head commit's UTC calendar date: the change's
    Start.
    """
    issue_number = classify_ref(ref)
    if issue_number is None:
        return None
    return (issue_number, utc_date(head_commit_timestamp))


def advisory(message: str) -> None:
    """Print one GitHub Actions warning annotation to stdout.

    The anticipated-failure posture's single channel: one ``::warning``
    line, titled for this tool, that the maintainer sees on the run —
    never a gate, never a red exit. Embedded newlines collapse to
    spaces so the annotation stays a single line.
    """
    print(f"::warning title=Enhancement factors::{' '.join(message.split())}")


class ApiError(Exception):
    """A GitHub transport or API failure.

    Everything the caller cannot treat as an anticipated skip — a
    non-2xx HTTP status, an undecodable body, a GraphQL error payload
    — raises this one type so the CLI modes advisory-catch a single
    failure kind. The message stays short and human-readable: the HTTP
    status and the API's own message text when the response carries
    one.
    """


def _http_error_message(error) -> str:
    """Render an HTTP error as ApiError text: status plus API message."""
    detail = error.reason
    try:
        body = json.loads(error.read().decode("utf-8"))
    except (ValueError, AttributeError):
        body = None
    if isinstance(body, dict) and body.get("message"):
        detail = body["message"]
    return f"HTTP {error.code}: {detail}"


def _decode_json(text: str, url: str):
    """Parse a response body, raising ApiError when it is not JSON."""
    try:
        return json.loads(text)
    except ValueError as error:
        raise ApiError(f"invalid JSON from {url}: {error}") from None


def http_post_json(url: str, headers: dict, payload: dict) -> dict:
    """POST a JSON payload and return the parsed JSON response body.

    The real transport — one of the only two places urllib appears —
    kept separate from ``GitHub`` so tests inject a fake here instead
    of patching the client. Sets ``Content-Type: application/json`` on
    top of the caller's headers; any non-2xx status raises ApiError.
    """
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={**headers, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        raise ApiError(_http_error_message(error)) from None
    except urllib.error.URLError as error:
        raise ApiError(f"request failed: {error.reason}") from None
    return _decode_json(body, url)


def http_get_json(url: str, headers: dict) -> object:
    """GET a URL and return the parsed JSON response body.

    The real transport's read side — with ``http_post_json``, the only
    two places urllib appears. Any non-2xx status raises ApiError.
    """
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        raise ApiError(_http_error_message(error)) from None
    except urllib.error.URLError as error:
        raise ApiError(f"request failed: {error.reason}") from None
    return _decode_json(body, url)


class GitHub:
    """The GitHub API client: GraphQL plus REST over injectable transports.

    ``post``/``get`` default to the module's real urllib transports;
    tests inject fakes at this seam so no test touches the network.
    """

    def __init__(self, token: str, owner: str, repo: str, post=None, get=None):
        self.token = token
        self.owner = owner
        self.repo = repo
        self._post = http_post_json if post is None else post
        self._get = http_get_json if get is None else get

    def graphql(self, query: str, variables: dict) -> dict:
        """Run one GraphQL query and return its ``data`` object.

        Posts to the GraphQL endpoint with the Bearer token; a
        response carrying a non-empty ``errors`` list or null ``data``
        is an API failure and raises ApiError.
        """
        envelope = self._post(
            "https://api.github.com/graphql",
            {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
            {"query": query, "variables": variables},
        )
        errors = envelope.get("errors")
        if errors:
            raise ApiError(f"GraphQL API error: {errors[0].get('message')}")
        data = envelope.get("data")
        if data is None:
            raise ApiError("GraphQL response carried no data")
        return data

    def rest(self, path: str) -> object:
        """GET one REST path under ``repos/{owner}/{repo}`` and parse it.

        Non-2xx statuses arrive as ApiError from the transport; the
        caller decides which are anticipated (a missing issue) and
        advisory-catches them.
        """
        return self._get(
            f"https://api.github.com/repos/{self.owner}/{self.repo}/{path}",
            {
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
            },
        )


# The DUNE organization's enhancement-factor project board, and the six
# field names the automation writes: the Start date, the pinned
# estimate, the three measured values, and the Factor band select.
BOARD_PROJECT_NUMBER = 43
FIELD_START_DATE = "Start date"
FIELD_ESTIMATE_DAYS = "Estimate days"
FIELD_IMPL_FACTOR = "Impl factor"
FIELD_DELIVERY_FACTOR = "Delivery factor"
FIELD_REVIEW_LATENCY = "Review latency"
FIELD_FACTOR_BAND = "Factor band"
FIELD_NAMES = (
    FIELD_START_DATE,
    FIELD_ESTIMATE_DAYS,
    FIELD_IMPL_FACTOR,
    FIELD_DELIVERY_FACTOR,
    FIELD_REVIEW_LATENCY,
    FIELD_FACTOR_BAND,
)

_BOARD_QUERY = """
query($login: String!, $number: Int!) {
  organization(login: $login) {
    projectV2(number: $number) {
      id
      fields(first: 20) {
        nodes {
          ... on ProjectV2Field {
            id
            name
          }
          ... on ProjectV2SingleSelectField {
            id
            name
            options {
              id
              name
            }
          }
        }
      }
    }
  }
}
"""


class Board(NamedTuple):
    """The resolved project board: the ids the write side needs.

    ``field_ids`` maps each expected field name to its ProjectV2 field
    id; ``option_ids`` maps (field name, option name) pairs — the
    Factor band options — to their option ids. Anything expected but
    absent lands in ``missing`` as a human-readable string naming what
    to create: a missing field or option is a board-configuration gap
    the caller advisory-names, never an exception.
    """

    project_id: str
    field_ids: dict[str, str]
    option_ids: dict[tuple[str, str], str]
    missing: tuple[str, ...]


def load_board(gh: GitHub) -> Board:
    """Resolve the board's project id, field ids, and option ids.

    One GraphQL query against the organization's project. A missing
    project (the board itself is gone) is an ApiError — without it
    nothing downstream can work — while missing fields and options are
    recorded in ``Board.missing`` for the caller to advisory-name.
    """
    data = gh.graphql(
        _BOARD_QUERY,
        {"login": gh.owner, "number": BOARD_PROJECT_NUMBER},
    )
    project = data.get("organization", {}).get("projectV2")
    if project is None:
        raise ApiError(
            f"project #{BOARD_PROJECT_NUMBER} not found "
            f"in the {gh.owner} organization"
        )
    nodes = project["fields"]["nodes"]
    by_name = {node["name"]: node for node in nodes}
    field_ids = {}
    missing = []
    for name in FIELD_NAMES:
        node = by_name.get(name)
        if node is None:
            missing.append(f'field "{name}"')
        else:
            field_ids[name] = node["id"]
    option_ids = {}
    band_node = by_name.get(FIELD_FACTOR_BAND)
    # A missing Factor band field subsumes its options: naming the
    # field is the actionable fix, so its options are not enumerated.
    # `options` is a plain list in the live schema — probed
    # 2026-12-23 — not a paginated connection.
    if band_node is not None:
        band_options = {
            option["name"]: option["id"] for option in band_node["options"]
        }
        for band in FACTOR_BANDS:
            if band in band_options:
                option_ids[(FIELD_FACTOR_BAND, band)] = band_options[band]
            else:
                missing.append(
                    f'option "{band}" on field "{FIELD_FACTOR_BAND}"'
                )
    return Board(
        project_id=project["id"],
        field_ids=field_ids,
        option_ids=option_ids,
        missing=tuple(missing),
    )


_ITEMS_QUERY = """
query($projectId: ID!, $cursor: String) {
  node(id: $projectId) {
    ... on ProjectV2 {
      items(first: 100, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          content {
            ... on Issue {
              number
            }
          }
        }
      }
    }
  }
}
"""


def find_item(gh: GitHub, board: Board, issue_number: int) -> str | None:
    """Return the board item id for the issue, or None when absent.

    Walks the project's items a page at a time. Only Issue content can
    match: the query selects ``number`` through an Issue-only fragment,
    so a pull-request or draft item simply carries no number to
    compare.
    """
    cursor = None
    while True:
        data = gh.graphql(
            _ITEMS_QUERY,
            {"projectId": board.project_id, "cursor": cursor},
        )
        items = data["node"]["items"]
        for node in items["nodes"]:
            content = node.get("content")
            if content is not None and content.get("number") == issue_number:
                return node["id"]
        page_info = items["pageInfo"]
        if not page_info["hasNextPage"]:
            return None
        cursor = page_info["endCursor"]


_ADD_ITEM_MUTATION = """
mutation($projectId: ID!, $contentId: ID!) {
  addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) {
    item {
      id
    }
  }
}
"""


def ensure_item(
    gh: GitHub, board: Board, issue_number: int, issue_node_id: str
) -> str:
    """Return the issue's board item id, adding the item when missing.

    Additive-only: an existing item is returned untouched — no
    mutation is issued — and a missing one is added. Nothing is ever
    removed.
    """
    existing = find_item(gh, board, issue_number)
    if existing is not None:
        return existing
    data = gh.graphql(
        _ADD_ITEM_MUTATION,
        {"projectId": board.project_id, "contentId": issue_node_id},
    )
    return data["addProjectV2ItemById"]["item"]["id"]


def fetch_issue(gh: GitHub, number: int) -> dict:
    """Fetch one issue's REST record.

    The compute mode reads the pinned estimate from ``body``, the
    close timestamps, and the ``not_planned`` reason from this record.
    A 404 arrives as ApiError from the transport for the caller to
    advisory-catch.
    """
    return gh.rest(f"issues/{number}")


def fetch_pulls(gh: GitHub) -> list[PullRequest]:
    """Fetch every pull request, mapped to PullRequest records.

    Pages ``pulls?state=all&per_page=100`` while full pages return,
    capped at ten pages — a thousand PRs is far beyond the changes this
    board tracks, and the cap keeps a pathological loop from running
    away. ``merged`` derives from ``merged_at``: a PR that closed
    unmerged never measures.
    """
    prs = []
    for page in range(1, 11):
        records = gh.rest(f"pulls?state=all&per_page=100&page={page}")
        prs.extend(
            PullRequest(
                number=record["number"],
                head_ref=record["head"]["ref"],
                created_at=record["created_at"],
                merged_at=record.get("merged_at"),
                merged=bool(record.get("merged_at")),
            )
            for record in records
        )
        if len(records) < 100:
            break
    return prs


_START_DATE_QUERY = """
query($item: ID!) {
  node(id: $item) {
    ... on ProjectV2Item {
      fieldValues(first: 20) {
        nodes {
          ... on ProjectV2ItemFieldDateValue {
            field {
              ... on ProjectV2FieldCommon {
                name
              }
            }
            date
          }
        }
      }
    }
  }
}
"""


def get_start_date(gh: GitHub, item_id: str) -> str | None:
    """Return the item's Start date value, or None when it is unset.

    One query over the item's field values, matching the Date value
    whose field is the board's Start date. Every no-value case reads
    the same — the field unset, the field absent from the board, or
    only non-date values on the item — because the start mode treats
    "no Start yet" as its write case, never an exception.
    """
    data = gh.graphql(_START_DATE_QUERY, {"item": item_id})
    node = data.get("node") or {}
    for value in (node.get("fieldValues") or {}).get("nodes", []):
        field = value.get("field")
        if field is not None and field.get("name") == FIELD_START_DATE:
            return value.get("date")
    return None


_SET_FIELD_MUTATION = """
mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $value: ProjectV2FieldValue!) {
  updateProjectV2ItemFieldValue(
    input: {
      projectId: $projectId
      itemId: $itemId
      fieldId: $fieldId
      value: $value
    }
  ) {
    projectV2Item {
      id
    }
  }
}
"""


def _mutate_field(
    gh: GitHub, board: Board, item_id: str, field_name: str, value: dict
) -> str:
    """Run one field-value mutation and return the item id it reports.

    The single write path under every set_field_* primitive: resolve
    the field id from the Board, send the updateProjectV2ItemFieldValue
    mutation with the caller's value payload, and return the mutation's
    ``projectV2Item.id``. A field absent from the Board is a caller bug
    — the CLI modes pre-check ``Board.missing`` — so it raises ApiError
    naming the field rather than writing against a guessed id.
    """
    field_id = board.field_ids.get(field_name)
    if field_id is None:
        raise ApiError(f'field "{field_name}" is missing from the board')
    data = gh.graphql(
        _SET_FIELD_MUTATION,
        {
            "projectId": board.project_id,
            "itemId": item_id,
            "fieldId": field_id,
            "value": value,
        },
    )
    return data["updateProjectV2ItemFieldValue"]["projectV2Item"]["id"]


def set_field_date(
    gh: GitHub,
    board: Board,
    item_id: str,
    field_name: str,
    value: datetime.date,
) -> str:
    """Write a Date field and return the mutation's item id."""
    return _mutate_field(
        gh, board, item_id, field_name, {"date": value.isoformat()}
    )


def set_field_number(
    gh: GitHub, board: Board, item_id: str, field_name: str, value: float
) -> str:
    """Write a Number field and return the mutation's item id."""
    return _mutate_field(gh, board, item_id, field_name, {"number": value})


def set_field_option(
    gh: GitHub,
    board: Board,
    item_id: str,
    field_name: str,
    option_name: str,
) -> str:
    """Write a single-select option and return the mutation's item id.

    The option's id resolves from the Board's (field, option) pairs;
    like a missing field, a missing option is a caller bug the CLI
    pre-checks via ``Board.missing`` and raises ApiError naming.
    """
    option_id = board.option_ids.get((field_name, option_name))
    if option_id is None:
        raise ApiError(
            f'option "{option_name}" on field "{field_name}" '
            "is missing from the board"
        )
    return _mutate_field(
        gh, board, item_id, field_name, {"singleSelectOptionId": option_id}
    )


def set_start_once(
    gh: GitHub, board: Board, item_id: str, start: datetime.date
) -> bool:
    """Write the Start date only when unset; True iff this call wrote it.

    The measurement's invariant: a change's Start is its issue branch's
    first push, recorded once and never updated afterward — later
    pushes to the same branch find the existing value and write
    nothing. Returns False, issuing no mutation at all, when the item
    already carries a Start date.
    """
    if get_start_date(gh, item_id) is not None:
        return False
    set_field_date(gh, board, item_id, FIELD_START_DATE, start)
    return True


def write_metrics(
    gh: GitHub, board: Board, item_id: str, metrics: dict
) -> None:
    """Write one change's derived metrics to its board item.

    Each of ``derive_metrics``' five values lands on its field — the
    four Number writes in the derivation's key order, then the Factor
    band option. A None value is an unresolvable metric and is simply
    not written: partial writes are the specified behavior, so a
    change without an implementation PR still records its estimate and
    delivery factor.
    """
    numbers = (
        ("estimate_days", FIELD_ESTIMATE_DAYS),
        ("impl_factor", FIELD_IMPL_FACTOR),
        ("delivery_factor", FIELD_DELIVERY_FACTOR),
        ("review_latency", FIELD_REVIEW_LATENCY),
    )
    for key, field_name in numbers:
        value = metrics.get(key)
        if value is not None:
            set_field_number(gh, board, item_id, field_name, value)
    band = metrics.get("factor_band")
    if band is not None:
        set_field_option(gh, board, item_id, FIELD_FACTOR_BAND, band)


def earliest_commit_date(gh: GitHub, branch: str) -> str | None:
    """Return the branch's earliest commit's committer date, or None.

    The commits list is newest-first, so the earliest commit is the
    LAST entry of the final page; pages walk while full 100-entry
    pages return, capped at twenty. A 404 — the branch is gone — and
    an empty list read as None: the sweep treats "no earliest commit"
    as advisory data, not an exception. Any other API failure still
    raises for the CLI to advisory-catch.
    """
    sha = urllib.parse.quote(branch, safe="")
    for page in range(1, 21):
        try:
            commits = gh.rest(f"commits?sha={sha}&per_page=100&page={page}")
        except ApiError as error:
            # The transport renders every non-2xx status as
            # "HTTP <code>: …"; only the 404 is anticipated here.
            if not str(error).startswith("HTTP 404:"):
                raise
            return None
        if not commits:
            return None
        if len(commits) < 100 or page == 20:
            return commits[-1]["commit"]["committer"]["date"]


def find_issue_branch(gh: GitHub, issue_number: int) -> str | None:
    """Return the change's issue branch, or None when none exists.

    Walks the repository's branches keeping names that classify to the
    issue — the apply phase's branches and non-issue branches drop out
    through ``classify_ref``. A single match resolves without further
    lookups. Several matches (a renumbered change, a stale branch)
    date each candidate's earliest commit, in listing order, and
    resolve to the earliest; branches whose earliest commit cannot be
    read sort last, and an all-way tie keeps listing order.
    """
    candidates = []
    for page in range(1, 11):
        branches = gh.rest(f"branches?per_page=100&page={page}")
        candidates.extend(
            record["name"]
            for record in branches
            if classify_ref(record["name"]) == issue_number
        )
        if len(branches) < 100:
            break
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]
    dated = [(earliest_commit_date(gh, name), name) for name in candidates]
    earliest = min(dated, key=lambda pair: (pair[0] is None, pair[0] or ""))
    return earliest[1]


_MEASUREMENTS_QUERY = """
query($projectId: ID!, $cursor: String) {
  node(id: $projectId) {
    ... on ProjectV2 {
      items(first: 100, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          content {
            ... on Issue {
              number
              state
            }
          }
          fieldValues(first: 20) {
            nodes {
              ... on ProjectV2ItemFieldNumberValue {
                field {
                  ... on ProjectV2FieldCommon {
                    name
                  }
                }
                number
              }
            }
          }
        }
      }
    }
  }
}
"""


def list_open_measurements(gh: GitHub, board: Board) -> list[int]:
    """List the board's closed issues with no Impl factor value.

    The weekly sweep's worklist: items whose issue is closed — the
    change is delivered — but whose Impl factor field carries no
    Number value, so the compute mode's write never landed (the change
    predates the measurement, or a run failed). Open issues and
    pull-request items never qualify: an open change is still in
    flight, and a PR item surfaces no issue state under the Issue-only
    fragment. Returns the issue numbers, sorted.
    """
    numbers = []
    cursor = None
    while True:
        data = gh.graphql(
            _MEASUREMENTS_QUERY,
            {"projectId": board.project_id, "cursor": cursor},
        )
        items = data["node"]["items"]
        for node in items["nodes"]:
            content = node.get("content")
            if content is None or content.get("state") != "CLOSED":
                continue
            measured = any(
                (value.get("field") or {}).get("name") == FIELD_IMPL_FACTOR
                for value in (node.get("fieldValues") or {}).get("nodes", [])
            )
            if not measured:
                numbers.append(content["number"])
        page_info = items["pageInfo"]
        if not page_info["hasNextPage"]:
            return sorted(numbers)
        cursor = page_info["endCursor"]


def github_from_env(args: argparse.Namespace) -> GitHub | None:
    """Build the API client from the environment, or None after an advisory.

    The token is the ``GH_TOKEN`` environment variable — in Actions the
    ``PROJECTS_PAT`` repository secret feeds it (ADR-0019), so the
    missing-token advisory names the secret. The repository context
    comes from ``--owner``/``--repo`` flags, falling back to Actions'
    ``GITHUB_REPOSITORY``; the flags exist so local runs work without
    the Actions environment. Either gap draws one advisory naming its
    remedy and yields None — the caller exits green.
    """
    token = os.environ.get("GH_TOKEN", "").strip()
    owner = getattr(args, "owner", None)
    repo = getattr(args, "repo", None)
    if not owner or not repo:
        repository = os.environ.get("GITHUB_REPOSITORY", "")
        if "/" in repository:
            owner, repo = repository.split("/", 1)
    if not token:
        advisory(
            "GH_TOKEN is not configured — store the project-writing "
            "credential as the PROJECTS_PAT repository secret "
            "(see docs/maintainer.md)"
        )
        return None
    if not owner or not repo:
        advisory(
            "no repository context — pass --owner and --repo, or run "
            "with GITHUB_REPOSITORY set"
        )
        return None
    return GitHub(token=token, owner=owner, repo=repo)


def run_start(args: argparse.Namespace) -> int:
    """Record a change's Start from its issue branch's first push.

    The push-triggered mode: a ref that is not an issue branch (main,
    the apply phase's branches, anything else) exits silently with no
    API call — pushes to other branches are routine, not advisory
    material. A matching ref resolves the board, the issue, and the
    item, then writes the Start date only when unset. Every
    anticipated failure is one advisory and a green exit.
    """
    push = classify_push(args.ref, args.timestamp)
    if push is None:
        return 0
    issue_number, start = push
    gh = github_from_env(args)
    if gh is None:
        return 0
    try:
        board = load_board(gh)
        if board.field_ids.get(FIELD_START_DATE) is None:
            advisory(
                f'project #{BOARD_PROJECT_NUMBER} is missing the '
                f'"{FIELD_START_DATE}" field — create it '
                "(see docs/measurement.md)"
            )
            return 0
        issue = fetch_issue(gh, issue_number)
        item_id = ensure_item(gh, board, issue_number, issue["node_id"])
        if set_start_once(gh, board, item_id, start):
            print(f"Start recorded for issue #{issue_number}: {start.isoformat()}")
        else:
            print(f"Start already set for issue #{issue_number}; left unchanged")
    except ApiError as error:
        advisory(f"start failed for issue #{issue_number}: {error}")
    return 0


def _board_or_advisory(gh: GitHub) -> Board | None:
    """load_board, or None after one advisory naming every gap.

    The compute and sweep modes' shared pre-check: the board itself
    must resolve (a missing project is an ApiError turned advisory),
    and every expected field and option must exist — a configuration
    gap draws one advisory naming all of them together, never a
    failure.
    """
    try:
        board = load_board(gh)
    except ApiError as error:
        advisory(str(error))
        return None
    if board.missing:
        advisory(
            f"project #{BOARD_PROJECT_NUMBER} is missing "
            + "; ".join(board.missing)
            + " — create them (see docs/measurement.md)"
        )
        return None
    return board


def _compute_issue(gh: GitHub, board: Board, issue_number: int) -> bool:
    """Compute and write one issue's metrics; True iff values landed.

    The per-issue path the close event and the weekly sweep share.
    Every anticipated case is one advisory and False — the issue is
    not closed, closed as not planned, carries no parseable estimate,
    or has no Start and no issue branch to backfill one from. A
    resolvable change ensures its board item, backfills Start from
    the issue branch's earliest commit when the push event never
    landed, and writes whatever the boundaries resolve (partial
    writes are the specified behavior). Any ApiError draws one
    advisory naming the issue so the sweep's loop continues.
    """
    try:
        issue = fetch_issue(gh, issue_number)
        if issue.get("closed_at") is None:
            advisory(f"issue #{issue_number} is not closed; nothing to compute")
            return False
        if is_not_planned(issue.get("state_reason")):
            advisory(
                f"issue #{issue_number} closed as not planned; "
                "no values written"
            )
            return False
        estimate, reason = parse_estimate(issue.get("body") or "")
        if estimate is None:
            advisory(f"issue #{issue_number}: {reason}")
            return False
        item_id = ensure_item(gh, board, issue_number, issue["node_id"])
        start_value = get_start_date(gh, item_id)
        if start_value is None:
            branch = find_issue_branch(gh, issue_number)
            earliest = earliest_commit_date(gh, branch) if branch else None
            if earliest is None:
                advisory(
                    f"no Start and no issue branch to backfill from "
                    f"for issue #{issue_number}"
                )
                return False
            start = utc_date(earliest)
            set_start_once(gh, board, item_id, start)
        else:
            start = datetime.date.fromisoformat(start_value)
        impl_pr = select_impl_pr(fetch_pulls(gh), issue_number)
        metrics = derive_metrics(
            estimate, start, impl_pr, utc_date(issue["closed_at"])
        )
        write_metrics(gh, board, item_id, metrics)
        print(f"metrics written for issue #{issue_number}")
        return True
    except ApiError as error:
        advisory(f"compute failed for issue #{issue_number}: {error}")
        return False


def run_compute(args: argparse.Namespace) -> int:
    """Compute and write one closed issue's factor fields.

    The close-event mode: one issue, the full advisory posture. The
    credential and board gaps draw their advisories here once; the
    per-issue path then runs shared with the sweep.
    """
    gh = github_from_env(args)
    if gh is None:
        return 0
    board = _board_or_advisory(gh)
    if board is None:
        return 0
    _compute_issue(gh, board, args.issue)
    return 0


def run_sweep(args: argparse.Namespace) -> int:
    """Backfill factor fields for closed items missing them.

    The weekly reconciliation: list the board's closed issues with no
    Impl factor value, then run the shared per-issue path for each
    with per-issue isolation — one issue's failure draws its advisory
    and the loop continues. The summary line counts what wrote.
    """
    gh = github_from_env(args)
    if gh is None:
        return 0
    board = _board_or_advisory(gh)
    if board is None:
        return 0
    try:
        numbers = list_open_measurements(gh, board)
    except ApiError as error:
        advisory(f"sweep listing failed: {error}")
        return 0
    measured = 0
    for number in numbers:
        if _compute_issue(gh, board, number):
            measured += 1
    print(f"sweep: {measured} measured, {len(numbers) - measured} skipped")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tools/enhancement_factors.py",
        description=(
            "Per-change enhancement factors: the unassisted baseline "
            "estimate divided by working-day durations between lifecycle "
            "timestamps, written to the project board."
        ),
    )
    subparsers = parser.add_subparsers(dest="mode", required=True)
    start_parser = subparsers.add_parser(
        "start",
        help="record a change's Start date from an issue-branch push",
    )
    start_parser.add_argument(
        "--ref",
        required=True,
        help="the pushed ref, e.g. refs/heads/42-add-data-catalog",
    )
    start_parser.add_argument(
        "--timestamp",
        required=True,
        help="the push's head-commit ISO-8601 timestamp",
    )
    compute_parser = subparsers.add_parser(
        "compute",
        help="compute and write one closed issue's factor fields",
    )
    compute_parser.add_argument(
        "--issue",
        type=int,
        required=True,
        help="the closed issue's number",
    )
    sweep_parser = subparsers.add_parser(
        "sweep",
        help="backfill factor fields for closed items missing them",
    )
    for mode_parser in (start_parser, compute_parser, sweep_parser):
        mode_parser.add_argument(
            "--owner",
            help="repository owner (defaults to GITHUB_REPOSITORY)",
        )
        mode_parser.add_argument(
            "--repo",
            help="repository name (defaults to GITHUB_REPOSITORY)",
        )
    args = parser.parse_args(argv)
    handlers = {
        "start": run_start,
        "compute": run_compute,
        "sweep": run_sweep,
    }
    return handlers[args.mode](args)


if __name__ == "__main__":
    sys.exit(main())
