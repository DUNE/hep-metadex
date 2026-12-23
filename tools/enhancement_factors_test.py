"""Unit tests for tools/enhancement_factors.py — stdlib unittest only.

This file covers the tool's pure compute core: the pinned estimate
label's parse, the working-day math (UTC date reduction, half-open
Monday–Friday counting, the duration floor, the factor cap, banding,
and the stored two-decimal precision), the per-change metric
derivations (implementation-PR selection, the not-planned skip
predicate, and the five board values), and the start mode's branch
classification. Everything under test is pure (no I/O, no network),
so every test calls the functions directly with literal inputs. The
CLI modes are later batches and are deliberately not exercised here.

Run from the repository root:

    uv run python -m unittest discover -s tools -p "*_test.py"
"""

import datetime
import importlib.util
import sys
import unittest
from pathlib import Path

# tools/ is not a package; load the module under test by file path so
# `python -m unittest discover -s tools` works without __init__.py.
_MODULE_PATH = Path(__file__).resolve().parent / "enhancement_factors.py"
_SPEC = importlib.util.spec_from_file_location("enhancement_factors", _MODULE_PATH)
enhancement_factors = importlib.util.module_from_spec(_SPEC)
sys.modules["enhancement_factors"] = enhancement_factors
_SPEC.loader.exec_module(enhancement_factors)


class ParseEstimateTest(unittest.TestCase):
    def test_parses_a_valid_estimate_label(self):
        value, reason = enhancement_factors.parse_estimate(
            "Resolve the flaky gate.\n\n**Estimate:** 2 days unassisted\n"
        )
        self.assertEqual(value, 2.0)
        self.assertEqual(reason, "")

    def test_first_match_wins_when_the_label_appears_twice(self):
        body = (
            "**Estimate:** 2 days unassisted\n"
            "\n"
            "An edit appended a second label: "
            "**Estimate:** 5 days unassisted\n"
        )
        value, reason = enhancement_factors.parse_estimate(body)
        self.assertEqual(value, 2.0)
        self.assertEqual(reason, "")

    def test_parses_the_lower_and_upper_bounds(self):
        low, low_reason = enhancement_factors.parse_estimate(
            "**Estimate:** 0.25 days unassisted"
        )
        high, high_reason = enhancement_factors.parse_estimate(
            "**Estimate:** 100 days unassisted"
        )
        self.assertEqual(low, 0.25)
        self.assertEqual(low_reason, "")
        self.assertEqual(high, 100.0)
        self.assertEqual(high_reason, "")

    def test_rejects_a_non_quarter_day_value_with_a_reason(self):
        value, reason = enhancement_factors.parse_estimate(
            "**Estimate:** 2.3 days unassisted"
        )
        self.assertIsNone(value)
        self.assertTrue(reason)

    def test_rejects_values_outside_the_sanity_bounds_with_reasons(self):
        low, low_reason = enhancement_factors.parse_estimate(
            "**Estimate:** 0.1 days unassisted"
        )
        high, high_reason = enhancement_factors.parse_estimate(
            "**Estimate:** 101 days unassisted"
        )
        self.assertIsNone(low)
        self.assertTrue(low_reason)
        self.assertIsNone(high)
        self.assertTrue(high_reason)

    def test_yields_the_skip_sentinel_when_the_label_is_absent(self):
        value, reason = enhancement_factors.parse_estimate(
            "An issue body with no estimate label at all."
        )
        self.assertIsNone(value)
        self.assertTrue(reason)

    def test_rejects_a_non_bold_label(self):
        value, reason = enhancement_factors.parse_estimate(
            "Estimate: 2 days unassisted"
        )
        self.assertIsNone(value)
        self.assertTrue(reason)


class WorkingDaysTest(unittest.TestCase):
    def test_a_same_day_span_counts_zero_and_floors_to_a_quarter_day(self):
        start = datetime.date(2026, 12, 22)  # a Tuesday
        elapsed = enhancement_factors.working_days(start, start)
        duration = enhancement_factors.duration_days(start, start)
        self.assertEqual(elapsed, 0.0)
        self.assertEqual(duration, 0.25)

    def test_friday_to_monday_counts_only_friday(self):
        friday = datetime.date(2026, 12, 18)
        monday = datetime.date(2026, 12, 21)
        self.assertEqual(enhancement_factors.working_days(friday, monday), 1.0)

    def test_monday_to_wednesday_counts_monday_and_tuesday(self):
        monday = datetime.date(2026, 12, 21)
        wednesday = datetime.date(2026, 12, 23)
        self.assertEqual(enhancement_factors.working_days(monday, wednesday), 2.0)

    def test_a_weekend_inside_a_span_contributes_nothing(self):
        # Wednesday 2026-12-23 -> Monday 2026-12-28 spans Saturday the
        # 26th and Sunday the 27th: only Wed, Thu, Fri count.
        wednesday = datetime.date(2026, 12, 23)
        monday = datetime.date(2026, 12, 28)
        self.assertEqual(enhancement_factors.working_days(wednesday, monday), 3.0)

    def test_a_multi_week_span_counts_every_weekday_in_range(self):
        # Monday 2026-12-07 -> Monday 2026-12-14: one whole working week.
        start = datetime.date(2026, 12, 7)
        end = datetime.date(2026, 12, 14)
        self.assertEqual(enhancement_factors.working_days(start, end), 5.0)

    def test_a_reversed_span_raises_value_error(self):
        end = datetime.date(2026, 12, 22)
        start = datetime.date(2026, 12, 23)
        with self.assertRaises(ValueError):
            enhancement_factors.working_days(start, end)


class UtcDateTest(unittest.TestCase):
    def test_reduces_a_z_suffixed_timestamp_to_its_utc_date(self):
        stamp = "2026-12-22T23:19:54Z"
        self.assertEqual(
            enhancement_factors.utc_date(stamp),
            datetime.date(2026, 12, 22),
        )

    def test_reduces_a_positive_offset_timestamp_to_the_prior_utc_day(self):
        # 01:19 at +02:00 is 23:19 the previous day in UTC.
        stamp = "2026-12-23T01:19:54+02:00"
        self.assertEqual(
            enhancement_factors.utc_date(stamp),
            datetime.date(2026, 12, 22),
        )

    def test_raises_value_error_on_unparseable_input(self):
        with self.assertRaises(ValueError):
            enhancement_factors.utc_date("not a timestamp")


class FactorMathTest(unittest.TestCase):
    def test_apply_cap_passes_values_through_and_caps_at_the_cap(self):
        self.assertEqual(enhancement_factors.apply_cap(1.33), 1.33)
        self.assertEqual(enhancement_factors.apply_cap(32.0), 16.0)

    def test_factor_band_places_each_band_edge_value(self):
        cases = [
            (0.99, "<1x"),
            (1.0, "1-2x"),
            (1.99, "1-2x"),
            (2.0, "2-4x"),
            (3.99, "2-4x"),
            (4.0, "4-8x"),
            (7.99, "4-8x"),
            (8.0, "8x+"),
            (16.0, "8x+"),
        ]
        for value, band in cases:
            with self.subTest(value=value):
                self.assertEqual(enhancement_factors.factor_band(value), band)

    def test_rounded_stores_two_decimals(self):
        self.assertEqual(enhancement_factors.rounded(4 / 3), 1.33)


def _make_pr(number, head_ref, created_at, merged_at=None, merged=False):
    """Build a PullRequest record with the unmerged state as default."""
    return enhancement_factors.PullRequest(
        number=number,
        head_ref=head_ref,
        created_at=created_at,
        merged_at=merged_at,
        merged=merged,
    )


class SelectImplPrTest(unittest.TestCase):
    def test_a_planning_pr_opened_earlier_is_never_selected(self):
        planning = _make_pr(
            7,
            "42-add-data-catalog",
            "2026-12-21T09:00:00Z",
            "2026-12-21T17:00:00Z",
            merged=True,
        )
        apply_pr = _make_pr(
            8,
            "42-apply-add-data-catalog",
            "2026-12-22T09:00:00Z",
            "2026-12-24T17:00:00Z",
            merged=True,
        )
        selected = enhancement_factors.select_impl_pr([planning, apply_pr], 42)
        self.assertEqual(selected, apply_pr)

    def test_an_unmerged_earliest_apply_pr_falls_back_to_the_merged_one(self):
        unmerged = _make_pr(
            9, "42-apply-add-data-catalog", "2026-12-21T09:00:00Z"
        )
        merged = _make_pr(
            10,
            "42-apply-add-data-catalog",
            "2026-12-22T09:00:00Z",
            "2026-12-24T17:00:00Z",
            merged=True,
        )
        selected = enhancement_factors.select_impl_pr([unmerged, merged], 42)
        self.assertEqual(selected, merged)

    def test_several_merged_apply_prs_select_the_earliest_opened(self):
        # Opened later but numbered lower and listed first: only the
        # earliest-opened rule selects the right record.
        later_opened = _make_pr(
            12,
            "42-apply-add-data-catalog",
            "2026-12-23T09:00:00Z",
            "2026-12-23T17:00:00Z",
            merged=True,
        )
        earlier_opened = _make_pr(
            15,
            "42-apply-add-data-catalog",
            "2026-12-22T09:00:00Z",
            "2026-12-24T17:00:00Z",
            merged=True,
        )
        selected = enhancement_factors.select_impl_pr(
            [later_opened, earlier_opened], 42
        )
        self.assertEqual(selected, earlier_opened)

    def test_no_merged_apply_pr_selects_none(self):
        planning = _make_pr(
            7,
            "42-add-data-catalog",
            "2026-12-21T09:00:00Z",
            "2026-12-21T17:00:00Z",
            merged=True,
        )
        unmerged_apply = _make_pr(
            9, "42-apply-add-data-catalog", "2026-12-22T09:00:00Z"
        )
        selected = enhancement_factors.select_impl_pr(
            [planning, unmerged_apply], 42
        )
        self.assertIsNone(selected)

    def test_another_issue_apply_pr_is_not_selected_for_this_issue(self):
        for head_ref in (
            "43-apply-add-data-catalog",
            "142-apply-add-data-catalog",
        ):
            with self.subTest(head_ref=head_ref):
                other = _make_pr(
                    11,
                    head_ref,
                    "2026-12-21T09:00:00Z",
                    "2026-12-21T17:00:00Z",
                    merged=True,
                )
                self.assertIsNone(
                    enhancement_factors.select_impl_pr([other], 42)
                )


class IsNotPlannedTest(unittest.TestCase):
    def test_true_only_for_the_not_planned_close_reason(self):
        self.assertTrue(enhancement_factors.is_not_planned("not_planned"))
        self.assertFalse(enhancement_factors.is_not_planned("completed"))
        self.assertFalse(enhancement_factors.is_not_planned(None))


class DeriveMetricsTest(unittest.TestCase):
    # The canonical change under measurement: a 4-day estimate, Start
    # Monday 2026-12-21, implementation PR opened Tuesday, merged
    # Thursday, issue closed Wednesday 2026-12-23.
    START = datetime.date(2026, 12, 21)  # a Monday
    CLOSED = datetime.date(2026, 12, 23)  # a Wednesday

    def _canonical_pr(self):
        return _make_pr(
            8,
            "42-apply-add-data-catalog",
            "2026-12-22T09:00:00Z",
            "2026-12-24T17:00:00Z",
            merged=True,
        )

    def _canonical_metrics(self):
        return enhancement_factors.derive_metrics(
            4.0, self.START, self._canonical_pr(), self.CLOSED
        )

    def test_returns_exactly_the_five_board_fields(self):
        self.assertEqual(
            set(self._canonical_metrics()),
            {
                "estimate_days",
                "impl_factor",
                "delivery_factor",
                "review_latency",
                "factor_band",
            },
        )

    def test_estimate_days_carries_the_estimate_through_unchanged(self):
        metrics = enhancement_factors.derive_metrics(
            2.5, self.START, self._canonical_pr(), self.CLOSED
        )
        self.assertEqual(metrics["estimate_days"], 2.5)

    def test_impl_factor_divides_the_estimate_by_working_days_to_the_impl_pr(self):
        # Start Monday -> PR opened Tuesday is one working day: 4 / 1.
        self.assertEqual(self._canonical_metrics()["impl_factor"], 4.0)

    def test_delivery_factor_divides_the_estimate_by_working_days_to_closure(self):
        # Start Monday -> closed Wednesday is two working days: 4 / 2.
        self.assertEqual(self._canonical_metrics()["delivery_factor"], 2.0)

    def test_review_latency_measures_working_days_from_open_to_merge(self):
        # PR opened Tuesday -> merged Thursday is two working days.
        self.assertEqual(self._canonical_metrics()["review_latency"], 2.0)

    def test_a_missing_impl_pr_nulls_the_impl_side_metrics(self):
        metrics = enhancement_factors.derive_metrics(
            4.0, self.START, None, self.CLOSED
        )
        self.assertIsNone(metrics["impl_factor"])
        self.assertIsNone(metrics["review_latency"])
        self.assertIsNone(metrics["factor_band"])

    def test_delivery_factor_computes_without_an_impl_pr(self):
        metrics = enhancement_factors.derive_metrics(
            4.0, self.START, None, self.CLOSED
        )
        self.assertEqual(metrics["delivery_factor"], 2.0)

    def test_a_missing_merge_timestamp_nulls_review_latency_only(self):
        impl_pr = _make_pr(
            8, "42-apply-add-data-catalog", "2026-12-22T09:00:00Z", merged=True
        )
        metrics = enhancement_factors.derive_metrics(
            4.0, self.START, impl_pr, self.CLOSED
        )
        self.assertIsNone(metrics["review_latency"])
        self.assertEqual(metrics["impl_factor"], 4.0)

    def test_a_same_day_open_and_merge_measures_the_floored_quarter_day(self):
        impl_pr = _make_pr(
            8,
            "42-apply-add-data-catalog",
            "2026-12-22T09:00:00Z",
            "2026-12-22T17:00:00Z",
            merged=True,
        )
        metrics = enhancement_factors.derive_metrics(
            4.0, self.START, impl_pr, self.CLOSED
        )
        self.assertEqual(metrics["review_latency"], 0.25)

    def test_a_pathological_impl_factor_caps_and_bands_at_the_top(self):
        # An 8-day estimate over a same-day span: 8 / 0.25 = 32, capped
        # at 16.0 and banded "8x+".
        impl_pr = _make_pr(
            8,
            "42-apply-add-data-catalog",
            "2026-12-21T14:00:00Z",
            "2026-12-21T17:00:00Z",
            merged=True,
        )
        metrics = enhancement_factors.derive_metrics(
            8.0, self.START, impl_pr, self.CLOSED
        )
        self.assertEqual(metrics["impl_factor"], 16.0)
        self.assertEqual(metrics["factor_band"], "8x+")

    def test_factor_band_agrees_with_the_stored_impl_factor_on_every_computed_case(self):
        # One case per band: the stored band must equal
        # factor_band(impl_factor) — the capped, rounded stored number.
        cases = [
            (0.5, "2026-12-22T09:00:00Z"),  # 0.5 working day -> "<1x"
            (1.5, "2026-12-22T09:00:00Z"),  # 1.5 -> "1-2x"
            (4.0, "2026-12-23T09:00:00Z"),  # 2.0 -> "2-4x"
            (4.0, "2026-12-22T09:00:00Z"),  # 4.0 -> "4-8x"
            (8.0, "2026-12-21T14:00:00Z"),  # capped 16.0 -> "8x+"
        ]
        for estimate, created in cases:
            with self.subTest(estimate=estimate, created=created):
                impl_pr = _make_pr(
                    8,
                    "42-apply-add-data-catalog",
                    created,
                    "2026-12-24T17:00:00Z",
                    merged=True,
                )
                metrics = enhancement_factors.derive_metrics(
                    estimate, self.START, impl_pr, self.CLOSED
                )
                self.assertEqual(
                    metrics["factor_band"],
                    enhancement_factors.factor_band(metrics["impl_factor"]),
                )


class ClassifyRefTest(unittest.TestCase):
    def test_a_full_ref_classifies_to_its_leading_issue_number(self):
        self.assertEqual(
            enhancement_factors.classify_ref("refs/heads/42-add-data-catalog"),
            42,
        )

    def test_a_bare_branch_name_classifies_to_its_leading_issue_number(self):
        self.assertEqual(
            enhancement_factors.classify_ref("42-add-data-catalog"), 42
        )

    def test_the_apply_branch_is_excluded(self):
        # The apply phase's branch is implementation work, not the
        # change's issue branch — in both full-ref and bare form.
        for ref in (
            "refs/heads/42-apply-add-data-catalog",
            "42-apply-add-data-catalog",
        ):
            with self.subTest(ref=ref):
                self.assertIsNone(enhancement_factors.classify_ref(ref))

    def test_non_issue_branch_shapes_classify_to_none(self):
        for ref in ("main", "add-data-catalog", "42-add_data-catalog", "42-"):
            with self.subTest(ref=ref):
                self.assertIsNone(enhancement_factors.classify_ref(ref))


class ClassifyPushTest(unittest.TestCase):
    def test_pairs_an_issue_branch_push_with_the_head_commit_utc_date(self):
        result = enhancement_factors.classify_push(
            "refs/heads/42-add-data-catalog", "2026-12-21T09:00:00Z"
        )
        self.assertEqual(result, (42, datetime.date(2026, 12, 21)))

    def test_returns_none_for_a_push_to_a_non_issue_branch(self):
        result = enhancement_factors.classify_push(
            "refs/heads/main", "2026-12-21T09:00:00Z"
        )
        self.assertIsNone(result)

    def test_reduces_an_offset_timestamp_to_its_utc_date(self):
        # 01:19 at +02:00 on the 23rd is 23:19 on the 22nd in UTC.
        result = enhancement_factors.classify_push(
            "42-add-data-catalog", "2026-12-23T01:19:54+02:00"
        )
        self.assertEqual(result, (42, datetime.date(2026, 12, 22)))


if __name__ == "__main__":
    unittest.main()
