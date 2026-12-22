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

Usage (from the repository root):

    uv run tools/enhancement_factors.py start
    uv run tools/enhancement_factors.py compute
    uv run tools/enhancement_factors.py sweep
"""

import argparse
import datetime
import re
import sys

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


def run_start(args: argparse.Namespace) -> int:
    """Landed by the GraphQL I/O and workflow batches (tasks 2.x, 3.1)."""
    raise NotImplementedError


def run_compute(args: argparse.Namespace) -> int:
    """Landed by the metrics, GraphQL I/O, and workflow batches (1.3, 2.x, 3.2)."""
    raise NotImplementedError


def run_sweep(args: argparse.Namespace) -> int:
    """Landed by the metrics, GraphQL I/O, and workflow batches (1.3, 2.x, 3.2)."""
    raise NotImplementedError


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
    subparsers.add_parser(
        "start",
        help="record a change's Start date from an issue-branch push",
    )
    subparsers.add_parser(
        "compute",
        help="compute and write one closed issue's factor fields",
    )
    subparsers.add_parser(
        "sweep",
        help="backfill factor fields for closed items missing them",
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
