"""Unit tests for tools/enhancement_factors.py — stdlib unittest only.

This batch covers the tool's pure compute core: the pinned estimate
label's parse and the working-day math — UTC date reduction, half-open
Monday–Friday counting, the duration floor, the factor cap, banding, and
the stored two-decimal precision. Everything under test is pure (no I/O,
no network), so every test calls the functions directly with literal
inputs. The CLI modes are later batches and are deliberately not
exercised here.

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


if __name__ == "__main__":
    unittest.main()
