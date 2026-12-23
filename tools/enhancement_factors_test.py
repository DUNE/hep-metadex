"""Unit tests for tools/enhancement_factors.py — stdlib unittest only.

This file covers the tool's pure compute core — the pinned estimate
label's parse, the working-day math (UTC date reduction, half-open
Monday–Friday counting, the duration floor, the factor cap, banding,
and the stored two-decimal precision), the per-change metric
derivations (implementation-PR selection, the not-planned skip
predicate, and the five board values), and the start mode's branch
classification — plus the GitHub I/O read layer: the advisory
annotation, the ApiError failure type, the urllib transports, the
GraphQL/REST client, the board resolution, item membership, and the
issue/pull-request fetches; and the GitHub I/O write layer: the Start
date's read and write-once behavior, the three field mutators, the
metric writes, and the sweep's earliest-commit, issue-branch, and
closed-unmeasured lookups. I/O tests inject fake transports at the
client's constructor seam and point the real transports at ``data:``
URLs or a patched urlopen, so no test touches the network. The CLI
modes are exercised end to end: the handlers construct their client
from a patched environment, the module-level transports are faked, and
every drive through main() asserts exit codes, annotations, log lines,
and the requests received — so the advisory-only posture (every
anticipated path exits green) is pinned per path.

Run from the repository root:

    uv run python -m unittest discover -s tools -p "*_test.py"
"""

import argparse
import base64
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest
import unittest.mock
import urllib.error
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


class AdvisoryTest(unittest.TestCase):
    def test_prints_exactly_one_annotation_line(self):
        with contextlib.redirect_stdout(io.StringIO()) as stdout:
            enhancement_factors.advisory("board is missing a field")
        self.assertEqual(
            stdout.getvalue(),
            "::warning title=Enhancement factors::"
            "board is missing a field\n",
        )


    def test_collapses_embedded_newlines_to_single_spaces(self):
        with contextlib.redirect_stdout(io.StringIO()) as stdout:
            enhancement_factors.advisory("line one\nline two")
        self.assertEqual(
            stdout.getvalue(),
            "::warning title=Enhancement factors::line one line two\n",
        )


def _data_url(payload):
    """A ``data:`` URL serving a JSON payload — urllib reads it locally."""
    encoded = base64.b64encode(json.dumps(payload).encode("utf-8")).decode(
        "ascii"
    )
    return f"data:application/json;base64,{encoded}"


class RealTransportTest(unittest.TestCase):
    def test_post_sets_the_json_content_type_header(self):
        with unittest.mock.patch("urllib.request.urlopen") as urlopen:
            urlopen.return_value = io.BytesIO(b"{}")
            enhancement_factors.http_post_json(
                "https://api.example.invalid/graphql",
                {"Authorization": "Bearer t0ken"},
                {"query": "query { x }"},
            )
        request = urlopen.call_args[0][0]
        headers = {name.lower(): value for name, value in request.header_items()}
        self.assertEqual(headers["content-type"], "application/json")

    def test_a_non_2xx_status_raises_api_error_with_status_and_message(self):
        def raise_404(*args):
            raise urllib.error.HTTPError(
                "https://api.example.invalid/issues/42",
                404,
                "Not Found",
                {},
                io.BytesIO(b'{"message": "Not Found", "errors": []}'),
            )

        for call in (
            lambda: enhancement_factors.http_get_json(
                "https://api.example.invalid/issues/42", {}
            ),
            lambda: enhancement_factors.http_post_json(
                "https://api.example.invalid/graphql", {}, {}
            ),
        ):
            with self.subTest(call=call):
                with unittest.mock.patch(
                    "urllib.request.urlopen", side_effect=raise_404
                ):
                    with self.assertRaises(
                        enhancement_factors.ApiError
                    ) as raised:
                        call()
                self.assertIn("404", str(raised.exception))
                self.assertIn("Not Found", str(raised.exception))

    def test_an_undecodable_body_raises_api_error(self):
        for call in (
            lambda: enhancement_factors.http_get_json(
                "data:text/plain,not-json", {}
            ),
            lambda: enhancement_factors.http_post_json(
                "data:text/plain,not-json", {}, {}
            ),
        ):
            with self.subTest(call=call):
                with self.assertRaises(enhancement_factors.ApiError):
                    call()

    def test_a_connection_failure_raises_api_error(self):
        def refuse(*args):
            raise urllib.error.URLError(ConnectionRefusedError())

        with unittest.mock.patch("urllib.request.urlopen", side_effect=refuse):
            with self.assertRaises(enhancement_factors.ApiError):
                enhancement_factors.http_get_json(
                    "https://api.example.invalid/", {}
                )

    def test_a_json_body_decodes_to_the_parsed_value(self):
        got = enhancement_factors.http_get_json(_data_url({"number": 42}), {})
        self.assertEqual(got, {"number": 42})
        posted = enhancement_factors.http_post_json(
            _data_url({"ok": True}), {}, {}
        )
        self.assertEqual(posted, {"ok": True})


class _FakePost:
    """A canned GraphQL transport: serves envelopes in order, records calls."""

    def __init__(self, envelopes=()):
        self.envelopes = list(envelopes)
        self.calls = []

    def __call__(self, url, headers, payload):
        self.calls.append(
            {"url": url, "headers": dict(headers), "payload": payload}
        )
        if not self.envelopes:
            raise AssertionError("unexpected extra GraphQL call")
        return self.envelopes.pop(0)

    @property
    def queries(self):
        return [call["payload"]["query"] for call in self.calls]

    @property
    def variables(self):
        return [call["payload"]["variables"] for call in self.calls]


class _FakeGet:
    """A canned REST transport: serves responses in order, records calls.

    A canned Exception instance is raised rather than returned, so a
    404 is faked exactly as the real transport reports it.
    """

    def __init__(self, responses=()):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, url, headers):
        self.calls.append({"url": url, "headers": dict(headers)})
        if not self.responses:
            raise AssertionError("unexpected extra REST call")
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    @property
    def urls(self):
        return [call["url"] for call in self.calls]


def _make_gh(post=None, get=None):
    """A GitHub client against the fake seams, with test-fixture ids."""
    return enhancement_factors.GitHub(
        token="t0ken", owner="dune", repo="hep-metadex", post=post, get=get
    )


class GraphQLClientTest(unittest.TestCase):
    def test_posts_the_query_and_variables_and_returns_data(self):
        envelope = {"data": {"viewer": {"login": "dune"}}}
        post = _FakePost([envelope])
        gh = _make_gh(post=post)
        data = gh.graphql("query { viewer { login } }", {"x": 1})
        self.assertEqual(data, {"viewer": {"login": "dune"}})
        self.assertEqual(post.calls[0]["url"], "https://api.github.com/graphql")
        self.assertEqual(
            post.calls[0]["headers"],
            {
                "Authorization": "Bearer t0ken",
                "Content-Type": "application/json",
            },
        )
        self.assertEqual(
            post.calls[0]["payload"],
            {"query": "query { viewer { login } }", "variables": {"x": 1}},
        )


    def test_a_nonempty_errors_list_raises_api_error(self):
        envelope = {
            "data": None,
            "errors": [{"message": "Field 'x' is invalid"}],
        }
        post = _FakePost([envelope])
        gh = _make_gh(post=post)
        with self.assertRaises(enhancement_factors.ApiError) as raised:
            gh.graphql("query { x }", {})
        self.assertIn("Field 'x' is invalid", str(raised.exception))


    def test_null_data_raises_api_error(self):
        post = _FakePost([{"data": None}])
        gh = _make_gh(post=post)
        with self.assertRaises(enhancement_factors.ApiError):
            gh.graphql("query { x }", {})


class RestClientTest(unittest.TestCase):
    def test_gets_the_repo_path_with_auth_and_accept_headers(self):
        issue = {"number": 42, "node_id": "I_42"}
        get = _FakeGet([issue])
        gh = _make_gh(get=get)
        self.assertEqual(gh.rest("issues/42"), issue)
        self.assertEqual(
            get.calls[0]["url"],
            "https://api.github.com/repos/dune/hep-metadex/issues/42",
        )
        self.assertEqual(
            get.calls[0]["headers"],
            {
                "Authorization": "Bearer t0ken",
                "Accept": "application/vnd.github+json",
            },
        )


    def test_a_404_from_the_transport_propagates_as_api_error(self):
        get = _FakeGet([enhancement_factors.ApiError("HTTP 404: Not Found")])
        gh = _make_gh(get=get)
        with self.assertRaises(enhancement_factors.ApiError):
            gh.rest("issues/42")


def _field_node(node_id, name):
    """A ProjectV2Field node — Date, Number, or Text fields."""
    return {"id": node_id, "name": name}


def _select_node(node_id, name, options):
    """A ProjectV2SingleSelectField node with its option list.

    Mirrors the live schema (probed 2026-12-23): ``options`` is a
    plain list of option objects, not a paginated connection.
    """
    return {
        "id": node_id,
        "name": name,
        "options": [
            {"id": f"{node_id}_opt{i}", "name": option}
            for i, option in enumerate(options)
        ],
    }


def _board_envelope(project_id, field_nodes):
    """A load_board GraphQL response for a project with these fields."""
    return {
        "data": {
            "organization": {
                "projectV2": {
                    "id": project_id,
                    "fields": {"nodes": field_nodes},
                }
            }
        }
    }


def _full_board_nodes():
    """A board carrying every expected field and every band option."""
    return [
        _field_node("F_TITLE", "Title"),
        _field_node("F_START", "Start date"),
        _field_node("F_ESTIMATE", "Estimate days"),
        _field_node("F_IMPL", "Impl factor"),
        _field_node("F_DELIVERY", "Delivery factor"),
        _field_node("F_REVIEW", "Review latency"),
        _select_node(
            "F_BAND", "Factor band", list(enhancement_factors.FACTOR_BANDS)
        ),
    ]


class LoadBoardTest(unittest.TestCase):
    def test_the_board_query_omits_pagination_on_options(self):
        # Verified live against GitHub's schema (2026-12-23): the
        # single-select field's `options` accepts no `first` argument
        # — sending one fails the whole board query.
        post = _FakePost([_board_envelope("PVT_1", _full_board_nodes())])
        enhancement_factors.load_board(_make_gh(post=post))
        self.assertNotIn("options(first:", post.queries[0])
        self.assertIn("options {", post.queries[0])

    def test_fills_field_ids_and_option_ids_from_the_project(self):
        post = _FakePost([_board_envelope("PVT_1", _full_board_nodes())])
        board = enhancement_factors.load_board(_make_gh(post=post))
        self.assertEqual(board.project_id, "PVT_1")
        self.assertEqual(
            board.field_ids,
            {
                "Start date": "F_START",
                "Estimate days": "F_ESTIMATE",
                "Impl factor": "F_IMPL",
                "Delivery factor": "F_DELIVERY",
                "Review latency": "F_REVIEW",
                "Factor band": "F_BAND",
            },
        )
        self.assertEqual(
            board.option_ids,
            {
                ("Factor band", "<1x"): "F_BAND_opt0",
                ("Factor band", "1-2x"): "F_BAND_opt1",
                ("Factor band", "2-4x"): "F_BAND_opt2",
                ("Factor band", "4-8x"): "F_BAND_opt3",
                ("Factor band", "8x+"): "F_BAND_opt4",
            },
        )
        self.assertEqual(board.missing, ())
        # The query resolves the org's project by login and number.
        self.assertEqual(
            post.variables[0], {"login": "dune", "number": 43}
        )


    def test_an_absent_expected_field_lands_in_missing_not_field_ids(self):
        nodes = [
            node for node in _full_board_nodes() if node["name"] != "Start date"
        ]
        post = _FakePost([_board_envelope("PVT_1", nodes)])
        board = enhancement_factors.load_board(_make_gh(post=post))
        self.assertEqual(board.missing, ('field "Start date"',))
        self.assertNotIn("Start date", board.field_ids)
        self.assertEqual(len(board.field_ids), 5)


    def test_an_absent_band_option_lands_in_missing(self):
        nodes = _full_board_nodes()
        nodes[-1] = _select_node(
            "F_BAND", "Factor band", ["<1x", "1-2x", "2-4x", "4-8x"]
        )
        post = _FakePost([_board_envelope("PVT_1", nodes)])
        board = enhancement_factors.load_board(_make_gh(post=post))
        self.assertEqual(
            board.missing, ('option "8x+" on field "Factor band"',)
        )
        self.assertNotIn(("Factor band", "8x+"), board.option_ids)


    def test_a_missing_factor_band_field_names_only_the_field(self):
        nodes = [
            node for node in _full_board_nodes() if node["name"] != "Factor band"
        ]
        post = _FakePost([_board_envelope("PVT_1", nodes)])
        board = enhancement_factors.load_board(_make_gh(post=post))
        self.assertEqual(board.missing, ('field "Factor band"',))


    def test_a_null_project_raises_api_error(self):
        post = _FakePost(
            [{"data": {"organization": {"projectV2": None}}}]
        )
        with self.assertRaises(enhancement_factors.ApiError):
            enhancement_factors.load_board(_make_gh(post=post))


def _items_page_envelope(nodes, has_next, end_cursor="cursor-1"):
    """One page of a project's items, as the find_item query returns it."""
    return {
        "data": {
            "node": {
                "items": {
                    "pageInfo": {
                        "hasNextPage": has_next,
                        "endCursor": end_cursor,
                    },
                    "nodes": nodes,
                }
            }
        }
    }


def _issue_item(item_id, number):
    """An item node whose content is an Issue with this number."""
    return {"id": item_id, "content": {"number": number}}


def _board():
    """A Board carrying only the project id the item queries need."""
    return enhancement_factors.Board(
        project_id="PVT_1", field_ids={}, option_ids={}, missing=()
    )


class FindItemTest(unittest.TestCase):
    def test_walks_pagination_and_returns_the_matching_item(self):
        pages = [
            _items_page_envelope(
                [_issue_item("ITM_40", 40), _issue_item("ITM_41", 41)],
                has_next=True,
                end_cursor="cursor-1",
            ),
            _items_page_envelope(
                [_issue_item("ITM_42", 42)], has_next=False
            ),
        ]
        post = _FakePost(pages)
        result = enhancement_factors.find_item(
            _make_gh(post=post), _board(), 42
        )
        self.assertEqual(result, "ITM_42")
        self.assertEqual(post.variables[0]["projectId"], "PVT_1")
        self.assertIsNone(post.variables[0]["cursor"])
        self.assertEqual(post.variables[1]["cursor"], "cursor-1")


    def test_a_pull_request_item_never_matches(self):
        pr_item = {"id": "ITM_PR", "content": {}}
        post = _FakePost(
            [_items_page_envelope([pr_item], has_next=False)]
        )
        result = enhancement_factors.find_item(
            _make_gh(post=post), _board(), 42
        )
        self.assertIsNone(result)


    def test_no_match_across_pages_returns_none(self):
        pages = [
            _items_page_envelope(
                [_issue_item("ITM_40", 40)], has_next=True, end_cursor="c1"
            ),
            _items_page_envelope(
                [_issue_item("ITM_41", 41)], has_next=False
            ),
        ]
        post = _FakePost(pages)
        result = enhancement_factors.find_item(
            _make_gh(post=post), _board(), 42
        )
        self.assertIsNone(result)
        self.assertEqual(len(post.calls), 2)


class EnsureItemTest(unittest.TestCase):
    def test_an_existing_item_is_returned_with_no_mutation(self):
        post = _FakePost(
            [
                _items_page_envelope(
                    [_issue_item("ITM_42", 42)], has_next=False
                )
            ]
        )
        result = enhancement_factors.ensure_item(
            _make_gh(post=post), _board(), 42, "I_42"
        )
        self.assertEqual(result, "ITM_42")
        self.assertEqual(len(post.calls), 1)
        self.assertFalse(
            any("addProjectV2ItemById" in query for query in post.queries)
        )


    def test_a_missing_item_is_added_and_the_new_id_returned(self):
        post = _FakePost(
            [
                _items_page_envelope(
                    [_issue_item("ITM_40", 40)], has_next=False
                ),
                {"data": {"addProjectV2ItemById": {"item": {"id": "ITM_NEW"}}}},
            ]
        )
        result = enhancement_factors.ensure_item(
            _make_gh(post=post), _board(), 42, "I_42"
        )
        self.assertEqual(result, "ITM_NEW")
        self.assertIn("addProjectV2ItemById", post.queries[1])
        self.assertEqual(
            post.variables[1], {"projectId": "PVT_1", "contentId": "I_42"}
        )


class FetchIssueTest(unittest.TestCase):
    def test_returns_the_issue_record_from_the_issues_path(self):
        issue = {
            "number": 42,
            "node_id": "I_42",
            "body": "**Estimate:** 2 days unassisted",
            "closed_at": "2026-12-23T10:00:00Z",
            "state_reason": "completed",
        }
        get = _FakeGet([issue])
        result = enhancement_factors.fetch_issue(_make_gh(get=get), 42)
        self.assertEqual(result, issue)
        self.assertEqual(
            get.urls,
            ["https://api.github.com/repos/dune/hep-metadex/issues/42"],
        )


    def test_a_404_raises_api_error(self):
        get = _FakeGet([enhancement_factors.ApiError("HTTP 404: Not Found")])
        with self.assertRaises(enhancement_factors.ApiError):
            enhancement_factors.fetch_issue(_make_gh(get=get), 42)


def _pull_record(number, head_ref, created_at, merged_at=None):
    """A REST pulls record, as GitHub returns it."""
    return {
        "number": number,
        "head": {"ref": head_ref},
        "created_at": created_at,
        "merged_at": merged_at,
    }


class FetchPullsTest(unittest.TestCase):
    PULLS_URL = (
        "https://api.github.com/repos/dune/hep-metadex/pulls"
        "?state=all&per_page=100&page=1"
    )

    def test_maps_records_with_merged_derived_from_merged_at(self):
        records = [
            _pull_record(
                8,
                "42-apply-add-data-catalog",
                "2026-12-22T09:00:00Z",
                "2026-12-24T17:00:00Z",
            ),
            _pull_record(9, "43-apply-fix-gate", "2026-12-23T09:00:00Z"),
        ]
        get = _FakeGet([records])
        prs = enhancement_factors.fetch_pulls(_make_gh(get=get))
        self.assertEqual(
            prs,
            [
                enhancement_factors.PullRequest(
                    number=8,
                    head_ref="42-apply-add-data-catalog",
                    created_at="2026-12-22T09:00:00Z",
                    merged_at="2026-12-24T17:00:00Z",
                    merged=True,
                ),
                enhancement_factors.PullRequest(
                    number=9,
                    head_ref="43-apply-fix-gate",
                    created_at="2026-12-23T09:00:00Z",
                    merged_at=None,
                    merged=False,
                ),
            ],
        )
        self.assertEqual(get.urls, [self.PULLS_URL])


    def test_paginates_while_full_pages_return(self):
        full_page_1 = [
            _pull_record(1000 + i, f"p1-{i}", "2026-12-01T09:00:00Z")
            for i in range(100)
        ]
        full_page_2 = [
            _pull_record(2000 + i, f"p2-{i}", "2026-12-02T09:00:00Z")
            for i in range(100)
        ]
        short_page = [
            _pull_record(3000 + i, f"p3-{i}", "2026-12-03T09:00:00Z")
            for i in range(3)
        ]
        get = _FakeGet([full_page_1, full_page_2, short_page])
        prs = enhancement_factors.fetch_pulls(_make_gh(get=get))
        self.assertEqual(len(prs), 203)
        self.assertEqual(
            get.urls,
            [
                self.PULLS_URL,
                self.PULLS_URL.removesuffix("page=1") + "page=2",
                self.PULLS_URL.removesuffix("page=1") + "page=3",
            ],
        )


    def test_caps_at_ten_pages(self):
        pages = [
            [
                _pull_record(page * 100 + i, f"p{page}-{i}", "2026-12-01T09:00:00Z")
                for i in range(100)
            ]
            for page in range(10)
        ]
        get = _FakeGet(pages)
        prs = enhancement_factors.fetch_pulls(_make_gh(get=get))
        self.assertEqual(len(prs), 1000)
        self.assertEqual(len(get.urls), 10)
        self.assertTrue(get.urls[-1].endswith("page=10"))


def _item_fields_envelope(nodes):
    """A get_start_date GraphQL response: the item's field-value nodes."""
    return {"data": {"node": {"fieldValues": {"nodes": nodes}}}}


def _date_value(name, date):
    """A ProjectV2ItemFieldDateValue node for a named field."""
    return {"field": {"name": name}, "date": date}


class GetStartDateTest(unittest.TestCase):
    def test_returns_the_items_start_date_value(self):
        post = _FakePost(
            [_item_fields_envelope([_date_value("Start date", "2026-12-21")])]
        )
        result = enhancement_factors.get_start_date(
            _make_gh(post=post), "ITM_42"
        )
        self.assertEqual(result, "2026-12-21")
        self.assertEqual(len(post.calls), 1)
        self.assertIn("ProjectV2ItemFieldDateValue", post.queries[0])
        self.assertEqual(post.variables[0], {"item": "ITM_42"})

    def test_an_item_with_no_start_date_value_yields_none(self):
        post = _FakePost(
            [_item_fields_envelope([_date_value("Sprint start", "2026-11-30")])]
        )
        result = enhancement_factors.get_start_date(
            _make_gh(post=post), "ITM_42"
        )
        self.assertIsNone(result)

    def test_non_date_field_values_are_ignored(self):
        nodes = [
            {"field": {"name": "Estimate days"}, "number": 4.0},
            _date_value("Start date", "2026-12-21"),
        ]
        post = _FakePost([_item_fields_envelope(nodes)])
        result = enhancement_factors.get_start_date(
            _make_gh(post=post), "ITM_42"
        )
        self.assertEqual(result, "2026-12-21")


def _writable_board():
    """A Board with every field and band option resolved, as load_board builds one."""
    return enhancement_factors.Board(
        project_id="PVT_1",
        field_ids={
            "Start date": "F_START",
            "Estimate days": "F_ESTIMATE",
            "Impl factor": "F_IMPL",
            "Delivery factor": "F_DELIVERY",
            "Review latency": "F_REVIEW",
            "Factor band": "F_BAND",
        },
        option_ids={
            ("Factor band", band): f"F_BAND_opt{i}"
            for i, band in enumerate(enhancement_factors.FACTOR_BANDS)
        },
        missing=(),
    )


def _mutation_envelope(item_id):
    """A successful updateProjectV2ItemFieldValue GraphQL response."""
    return {
        "data": {
            "updateProjectV2ItemFieldValue": {
                "projectV2Item": {"id": item_id}
            }
        }
    }


class SetFieldDateTest(unittest.TestCase):
    def test_sends_the_mutation_and_returns_the_item_id(self):
        post = _FakePost([_mutation_envelope("ITM_42")])
        result = enhancement_factors.set_field_date(
            _make_gh(post=post),
            _writable_board(),
            "ITM_42",
            "Start date",
            datetime.date(2026, 12, 22),
        )
        self.assertEqual(result, "ITM_42")
        self.assertIn("updateProjectV2ItemFieldValue", post.queries[0])
        self.assertEqual(
            post.variables[0],
            {
                "projectId": "PVT_1",
                "itemId": "ITM_42",
                "fieldId": "F_START",
                "value": {"date": "2026-12-22"},
            },
        )

    def test_a_field_absent_from_the_board_raises_api_error_naming_it(self):
        full = _writable_board()
        board = full._replace(
            field_ids={
                name: field_id
                for name, field_id in full.field_ids.items()
                if name != "Start date"
            }
        )
        post = _FakePost([])
        with self.assertRaises(enhancement_factors.ApiError) as raised:
            enhancement_factors.set_field_date(
                _make_gh(post=post),
                board,
                "ITM_42",
                "Start date",
                datetime.date(2026, 12, 22),
            )
        self.assertIn("Start date", str(raised.exception))
        self.assertEqual(post.calls, [])


class SetFieldNumberTest(unittest.TestCase):
    def test_sends_the_number_value_with_the_fields_id(self):
        post = _FakePost([_mutation_envelope("ITM_42")])
        result = enhancement_factors.set_field_number(
            _make_gh(post=post),
            _writable_board(),
            "ITM_42",
            "Impl factor",
            4.0,
        )
        self.assertEqual(result, "ITM_42")
        self.assertIn("updateProjectV2ItemFieldValue", post.queries[0])
        self.assertEqual(
            post.variables[0],
            {
                "projectId": "PVT_1",
                "itemId": "ITM_42",
                "fieldId": "F_IMPL",
                "value": {"number": 4.0},
            },
        )


class SetFieldOptionTest(unittest.TestCase):
    def test_sends_the_option_id_looked_up_from_the_board(self):
        post = _FakePost([_mutation_envelope("ITM_42")])
        result = enhancement_factors.set_field_option(
            _make_gh(post=post),
            _writable_board(),
            "ITM_42",
            "Factor band",
            "4-8x",
        )
        self.assertEqual(result, "ITM_42")
        self.assertIn("updateProjectV2ItemFieldValue", post.queries[0])
        self.assertEqual(
            post.variables[0],
            {
                "projectId": "PVT_1",
                "itemId": "ITM_42",
                "fieldId": "F_BAND",
                "value": {"singleSelectOptionId": "F_BAND_opt3"},
            },
        )

    def test_a_missing_option_raises_api_error_naming_it(self):
        full = _writable_board()
        board = full._replace(option_ids={})
        post = _FakePost([])
        with self.assertRaises(enhancement_factors.ApiError) as raised:
            enhancement_factors.set_field_option(
                _make_gh(post=post), board, "ITM_42", "Factor band", "4-8x"
            )
        self.assertIn("4-8x", str(raised.exception))
        self.assertEqual(post.calls, [])


class SetStartOnceTest(unittest.TestCase):
    def test_an_already_set_start_returns_false_with_no_mutation(self):
        post = _FakePost(
            [_item_fields_envelope([_date_value("Start date", "2026-12-21")])]
        )
        result = enhancement_factors.set_start_once(
            _make_gh(post=post),
            _writable_board(),
            "ITM_42",
            datetime.date(2026, 12, 22),
        )
        self.assertFalse(result)
        self.assertEqual(len(post.calls), 1)
        self.assertFalse(
            any("updateProjectV2ItemFieldValue" in query for query in post.queries)
        )

    def test_an_unset_start_writes_the_date_and_returns_true(self):
        post = _FakePost(
            [_item_fields_envelope([]), _mutation_envelope("ITM_42")]
        )
        result = enhancement_factors.set_start_once(
            _make_gh(post=post),
            _writable_board(),
            "ITM_42",
            datetime.date(2026, 12, 22),
        )
        self.assertTrue(result)
        self.assertEqual(len(post.calls), 2)
        self.assertIn("updateProjectV2ItemFieldValue", post.queries[1])
        self.assertEqual(
            post.variables[1],
            {
                "projectId": "PVT_1",
                "itemId": "ITM_42",
                "fieldId": "F_START",
                "value": {"date": "2026-12-22"},
            },
        )


class WriteMetricsTest(unittest.TestCase):
    def test_a_full_dict_writes_four_numbers_and_the_band_option(self):
        metrics = {
            "estimate_days": 4.0,
            "impl_factor": 4.0,
            "delivery_factor": 2.0,
            "review_latency": 2.0,
            "factor_band": "4-8x",
        }
        post = _FakePost([_mutation_envelope("ITM_42")] * 5)
        result = enhancement_factors.write_metrics(
            _make_gh(post=post), _writable_board(), "ITM_42", metrics
        )
        self.assertIsNone(result)
        self.assertEqual(len(post.calls), 5)
        expected = [
            ("F_ESTIMATE", {"number": 4.0}),
            ("F_IMPL", {"number": 4.0}),
            ("F_DELIVERY", {"number": 2.0}),
            ("F_REVIEW", {"number": 2.0}),
            ("F_BAND", {"singleSelectOptionId": "F_BAND_opt3"}),
        ]
        for variables, (field_id, value) in zip(post.variables, expected):
            with self.subTest(field_id=field_id):
                self.assertEqual(
                    variables,
                    {
                        "projectId": "PVT_1",
                        "itemId": "ITM_42",
                        "fieldId": field_id,
                        "value": value,
                    },
                )

    def test_none_valued_metrics_are_skipped_entirely(self):
        metrics = {
            "estimate_days": 4.0,
            "impl_factor": None,
            "delivery_factor": 2.0,
            "review_latency": None,
            "factor_band": None,
        }
        post = _FakePost([_mutation_envelope("ITM_42")] * 2)
        enhancement_factors.write_metrics(
            _make_gh(post=post), _writable_board(), "ITM_42", metrics
        )
        written_fields = [variables["fieldId"] for variables in post.variables]
        self.assertEqual(written_fields, ["F_ESTIMATE", "F_DELIVERY"])
        self.assertNotIn("F_IMPL", written_fields)
        self.assertNotIn("F_REVIEW", written_fields)
        self.assertNotIn("F_BAND", written_fields)


def _commit_record(date):
    """A REST commits-list entry, as GitHub returns it (newest first)."""
    return {"sha": f"sha-{date}", "commit": {"committer": {"date": date}}}


class EarliestCommitDateTest(unittest.TestCase):
    COMMITS_URL = (
        "https://api.github.com/repos/dune/hep-metadex/commits"
        "?sha=42-add-foo&per_page=100&page=1"
    )

    def test_a_single_page_returns_its_last_entrys_committer_date(self):
        commits = [
            _commit_record("2026-12-05T09:00:00Z"),
            _commit_record("2026-12-01T09:00:00Z"),
            _commit_record("2026-11-28T09:00:00Z"),
        ]
        get = _FakeGet([commits])
        result = enhancement_factors.earliest_commit_date(
            _make_gh(get=get), "42-add-foo"
        )
        self.assertEqual(result, "2026-11-28T09:00:00Z")
        self.assertEqual(get.urls, [self.COMMITS_URL])

    def test_a_404_yields_none(self):
        get = _FakeGet([enhancement_factors.ApiError("HTTP 404: Not Found")])
        result = enhancement_factors.earliest_commit_date(
            _make_gh(get=get), "42-gone"
        )
        self.assertIsNone(result)

    def test_walks_to_the_next_page_while_full_pages_return(self):
        full_page = [
            _commit_record(f"2026-12-05T09:00:{i:02d}Z") for i in range(100)
        ]
        short_page = [_commit_record("2026-11-20T09:00:00Z")]
        get = _FakeGet([full_page, short_page])
        result = enhancement_factors.earliest_commit_date(
            _make_gh(get=get), "42-add-foo"
        )
        self.assertEqual(result, "2026-11-20T09:00:00Z")
        self.assertEqual(
            get.urls,
            [
                self.COMMITS_URL,
                self.COMMITS_URL.removesuffix("page=1") + "page=2",
            ],
        )

    def test_an_empty_list_yields_none(self):
        get = _FakeGet([[]])
        result = enhancement_factors.earliest_commit_date(
            _make_gh(get=get), "42-add-foo"
        )
        self.assertIsNone(result)
        self.assertEqual(len(get.urls), 1)

    def test_a_non_404_api_error_propagates(self):
        get = _FakeGet(
            [enhancement_factors.ApiError("HTTP 500: Server Error")]
        )
        with self.assertRaises(enhancement_factors.ApiError):
            enhancement_factors.earliest_commit_date(
                _make_gh(get=get), "42-add-foo"
            )

    def test_caps_at_twenty_pages(self):
        pages = [
            [_commit_record(f"2026-12-01T09:00:{i:02d}Z") for i in range(100)]
            for _ in range(19)
        ]
        pages.append(
            [_commit_record(f"2026-11-01T09:00:{i:02d}Z") for i in range(100)]
        )
        get = _FakeGet(pages)
        result = enhancement_factors.earliest_commit_date(
            _make_gh(get=get), "42-add-foo"
        )
        self.assertEqual(result, "2026-11-01T09:00:99Z")
        self.assertEqual(len(get.urls), 20)
        self.assertTrue(get.urls[-1].endswith("page=20"))


def _branch_record(name):
    """A REST branches-list entry, as GitHub returns it."""
    return {"name": name, "commit": {"sha": "abc123"}}


class FindIssueBranchTest(unittest.TestCase):
    BRANCHES_URL = (
        "https://api.github.com/repos/dune/hep-metadex/branches"
        "?per_page=100&page=1"
    )

    def _commits_url(self, branch):
        return (
            "https://api.github.com/repos/dune/hep-metadex/commits"
            f"?sha={branch}&per_page=100&page=1"
        )

    def test_picks_the_matching_issue_branch_from_the_branch_list(self):
        branches = [
            _branch_record("42-add-foo"),
            _branch_record("42-apply-add-foo"),
            _branch_record("main"),
            _branch_record("43-add-bar"),
        ]
        get = _FakeGet([branches])
        result = enhancement_factors.find_issue_branch(
            _make_gh(get=get), 42
        )
        self.assertEqual(result, "42-add-foo")
        # A single match resolves without dating its commits.
        self.assertEqual(get.urls, [self.BRANCHES_URL])

    def test_no_matching_branch_yields_none(self):
        branches = [_branch_record("main"), _branch_record("43-add-bar")]
        get = _FakeGet([branches])
        result = enhancement_factors.find_issue_branch(
            _make_gh(get=get), 42
        )
        self.assertIsNone(result)

    def test_two_matching_branches_resolve_to_the_earlier_commits(self):
        branches = [
            _branch_record("42-fix-gate"),
            _branch_record("42-add-data-catalog"),
        ]
        get = _FakeGet(
            [
                branches,
                [_commit_record("2026-12-05T09:00:00Z")],
                [_commit_record("2026-12-01T09:00:00Z")],
            ]
        )
        result = enhancement_factors.find_issue_branch(
            _make_gh(get=get), 42
        )
        self.assertEqual(result, "42-add-data-catalog")
        self.assertEqual(
            get.urls,
            [
                self.BRANCHES_URL,
                self._commits_url("42-fix-gate"),
                self._commits_url("42-add-data-catalog"),
            ],
        )

    def test_an_undatable_branch_sorts_after_a_dated_one(self):
        branches = [
            _branch_record("42-gone-branch"),
            _branch_record("42-add-data-catalog"),
        ]
        get = _FakeGet(
            [
                branches,
                enhancement_factors.ApiError("HTTP 404: Not Found"),
                [_commit_record("2026-12-01T09:00:00Z")],
            ]
        )
        result = enhancement_factors.find_issue_branch(
            _make_gh(get=get), 42
        )
        self.assertEqual(result, "42-add-data-catalog")

    def test_caps_at_ten_branch_pages(self):
        pages = [
            [_branch_record(f"other-{page}-{i}") for i in range(100)]
            for page in range(10)
        ]
        get = _FakeGet(pages)
        result = enhancement_factors.find_issue_branch(
            _make_gh(get=get), 42
        )
        self.assertIsNone(result)
        self.assertEqual(len(get.urls), 10)
        self.assertTrue(get.urls[-1].endswith("page=10"))


def _measurement_item(number, state, number_values=()):
    """An item node with Issue content and Number field values."""
    return {
        "content": {"number": number, "state": state},
        "fieldValues": {
            "nodes": [
                {"field": {"name": name}, "number": value}
                for name, value in number_values
            ]
        },
    }


class ListOpenMeasurementsTest(unittest.TestCase):
    def test_returns_a_closed_issue_without_an_impl_factor_value(self):
        nodes = [
            _measurement_item(42, "CLOSED", [("Estimate days", 4.0)]),
        ]
        post = _FakePost([_items_page_envelope(nodes, has_next=False)])
        result = enhancement_factors.list_open_measurements(
            _make_gh(post=post), _board()
        )
        self.assertEqual(result, [42])
        self.assertIn("ProjectV2ItemFieldNumberValue", post.queries[0])
        self.assertEqual(
            post.variables[0], {"projectId": "PVT_1", "cursor": None}
        )

    def test_only_closed_unmeasured_issues_qualify(self):
        pr_item = {"content": {}, "fieldValues": {"nodes": []}}
        nodes = [
            _measurement_item(42, "CLOSED"),
            _measurement_item(43, "CLOSED", [("Impl factor", 4.0)]),
            _measurement_item(44, "OPEN"),
            pr_item,
        ]
        post = _FakePost([_items_page_envelope(nodes, has_next=False)])
        result = enhancement_factors.list_open_measurements(
            _make_gh(post=post), _board()
        )
        self.assertEqual(result, [42])

    def test_walks_items_across_a_cursor_boundary(self):
        pages = [
            _items_page_envelope(
                [_measurement_item(40, "CLOSED")],
                has_next=True,
                end_cursor="cursor-1",
            ),
            _items_page_envelope(
                [_measurement_item(42, "CLOSED")], has_next=False
            ),
        ]
        post = _FakePost(pages)
        result = enhancement_factors.list_open_measurements(
            _make_gh(post=post), _board()
        )
        self.assertEqual(result, [40, 42])
        self.assertEqual(post.variables[0]["cursor"], None)
        self.assertEqual(post.variables[1]["cursor"], "cursor-1")

    def test_the_result_is_sorted(self):
        nodes = [
            _measurement_item(45, "CLOSED"),
            _measurement_item(42, "CLOSED"),
        ]
        post = _FakePost([_items_page_envelope(nodes, has_next=False)])
        result = enhancement_factors.list_open_measurements(
            _make_gh(post=post), _board()
        )
        self.assertEqual(result, [42, 45])


# --- CLI modes: env-based construction and the three handlers -------------
#
# The handlers build their own GitHub client from the environment, so
# these tests patch the module-level transports (the client binds them
# at construction) and drive main() exactly as the workflows do,
# asserting exit codes, ::warning annotations, log lines, and the
# requests the fakes received. Empty fakes double as "no call may
# happen" sentinels: any transport use fails the test.


def _drive(argv, environ, post=None, get=None):
    """Run main(argv) under a patched env and transports; (exit, stdout)."""
    out = io.StringIO()
    with unittest.mock.patch.dict(os.environ, environ, clear=True):
        with contextlib.redirect_stdout(out):
            with unittest.mock.patch.object(
                enhancement_factors, "http_post_json", post or _FakePost()
            ), unittest.mock.patch.object(
                enhancement_factors, "http_get_json", get or _FakeGet()
            ):
                code = enhancement_factors.main(argv)
    return code, out.getvalue()


def _env(**extra):
    """The handlers' usual environment: a token and a repository."""
    environ = {"GH_TOKEN": "t0ken", "GITHUB_REPOSITORY": "dune/hep-metadex"}
    environ.update(extra)
    return environ


def _no_env(**extra):
    """An environment with the given keys and nothing else."""
    environ = {}
    environ.update(extra)
    return environ


def _issue_record(number, *, body="", closed_at=None, state_reason=None):
    """A REST issue record as fetch_issue returns it."""
    return {
        "number": number,
        "node_id": f"I_{number}",
        "body": body,
        "closed_at": closed_at,
        "state_reason": state_reason,
    }


def _add_item_envelope(item_id):
    """A successful addProjectV2ItemById GraphQL response."""
    return {"data": {"addProjectV2ItemById": {"item": {"id": item_id}}}}


def _empty_items_envelope():
    """One items page carrying no nodes and no next page."""
    return _items_page_envelope([], has_next=False)


class GithubFromEnvTest(unittest.TestCase):
    def test_flags_override_the_environment(self):
        args = argparse.Namespace(owner="other", repo="elsewhere")
        with unittest.mock.patch.dict(
            os.environ, _env(), clear=True
        ), contextlib.redirect_stdout(io.StringIO()):
            gh = enhancement_factors.github_from_env(args)
        self.assertEqual((gh.owner, gh.repo, gh.token), ("other", "elsewhere", "t0ken"))

    def test_the_repository_environment_splits_owner_and_repo(self):
        args = argparse.Namespace(owner=None, repo=None)
        with unittest.mock.patch.dict(
            os.environ, _env(), clear=True
        ), contextlib.redirect_stdout(io.StringIO()):
            gh = enhancement_factors.github_from_env(args)
        self.assertEqual((gh.owner, gh.repo), ("dune", "hep-metadex"))

    def test_a_missing_token_draws_the_credential_advisory(self):
        args = argparse.Namespace(owner=None, repo=None)
        environ = _no_env(GITHUB_REPOSITORY="dune/hep-metadex")
        out = io.StringIO()
        with unittest.mock.patch.dict(
            os.environ, environ, clear=True
        ), contextlib.redirect_stdout(out):
            gh = enhancement_factors.github_from_env(args)
        self.assertIsNone(gh)
        self.assertIn("::warning", out.getvalue())
        self.assertIn("PROJECTS_PAT", out.getvalue())

    def test_no_repository_context_draws_an_advisory(self):
        args = argparse.Namespace(owner=None, repo=None)
        out = io.StringIO()
        with unittest.mock.patch.dict(
            os.environ, _no_env(GH_TOKEN="t0ken"), clear=True
        ), contextlib.redirect_stdout(out):
            gh = enhancement_factors.github_from_env(args)
        self.assertIsNone(gh)
        self.assertIn("::warning", out.getvalue())
        self.assertIn("--owner", out.getvalue())


class RunStartTest(unittest.TestCase):
    def test_a_non_issue_ref_exits_silently_without_any_call(self):
        for ref in ("refs/heads/main", "refs/heads/42-apply-add-data-catalog"):
            with self.subTest(ref=ref):
                post, get = _FakePost(), _FakeGet()
                code, out = _drive(
                    ["start", "--ref", ref, "--timestamp", "2026-12-23T10:00:00Z"],
                    _env(),
                    post=post,
                    get=get,
                )
                self.assertEqual(code, 0)
                self.assertEqual(out, "")
                self.assertEqual(post.calls, [])
                self.assertEqual(get.calls, [])

    def test_a_missing_credential_draws_the_pat_advisory(self):
        code, out = _drive(
            [
                "start",
                "--ref",
                "refs/heads/42-add-data-catalog",
                "--timestamp",
                "2026-12-23T10:00:00Z",
            ],
            _no_env(GITHUB_REPOSITORY="dune/hep-metadex"),
        )
        self.assertEqual(code, 0)
        self.assertIn("::warning", out)
        self.assertIn("PROJECTS_PAT", out)

    def test_a_missing_start_date_field_draws_the_field_advisory(self):
        nodes = [
            node
            for node in _full_board_nodes()
            if node["name"] != "Start date"
        ]
        post = _FakePost([_board_envelope("PVT_1", nodes)])
        code, out = _drive(
            [
                "start",
                "--ref",
                "refs/heads/42-add-data-catalog",
                "--timestamp",
                "2026-12-23T10:00:00Z",
            ],
            _env(),
            post=post,
        )
        self.assertEqual(code, 0)
        self.assertIn("::warning", out)
        self.assertIn("Start date", out)

    def test_a_first_push_records_the_start_date(self):
        post = _FakePost(
            [
                _board_envelope("PVT_1", _full_board_nodes()),
                _empty_items_envelope(),
                _add_item_envelope("ITM_42"),
                _item_fields_envelope([]),
                _mutation_envelope("ITM_42"),
            ]
        )
        get = _FakeGet([_issue_record(42)])
        code, out = _drive(
            [
                "start",
                "--ref",
                "refs/heads/42-add-data-catalog",
                "--timestamp",
                "2026-12-23T10:00:00Z",
            ],
            _env(),
            post=post,
            get=get,
        )
        self.assertEqual(code, 0)
        self.assertIn("Start recorded for issue #42: 2026-12-23", out)
        self.assertEqual(
            post.variables[-1],
            {
                "projectId": "PVT_1",
                "itemId": "ITM_42",
                "fieldId": "F_START",
                "value": {"date": "2026-12-23"},
            },
        )

    def test_a_later_push_leaves_an_existing_start_unchanged(self):
        post = _FakePost(
            [
                _board_envelope("PVT_1", _full_board_nodes()),
                _empty_items_envelope(),
                _add_item_envelope("ITM_42"),
                _item_fields_envelope([_date_value("Start date", "2026-12-20")]),
            ]
        )
        get = _FakeGet([_issue_record(42)])
        code, out = _drive(
            [
                "start",
                "--ref",
                "refs/heads/42-add-data-catalog",
                "--timestamp",
                "2026-12-23T10:00:00Z",
            ],
            _env(),
            post=post,
            get=get,
        )
        self.assertEqual(code, 0)
        self.assertIn("Start already set for issue #42", out)
        self.assertFalse(
            any("updateProjectV2ItemFieldValue" in q for q in post.queries)
        )


class RunComputeTest(unittest.TestCase):
    def test_a_missing_credential_draws_the_pat_advisory(self):
        code, out = _drive(
            ["compute", "--issue", "42"],
            _no_env(GITHUB_REPOSITORY="dune/hep-metadex"),
        )
        self.assertEqual(code, 0)
        self.assertIn("::warning", out)
        self.assertIn("PROJECTS_PAT", out)

    def test_a_404_issue_draws_the_advisory_naming_the_number(self):
        post = _FakePost([_board_envelope("PVT_1", _full_board_nodes())])
        get = _FakeGet([enhancement_factors.ApiError("HTTP 404: Not Found")])
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertIn("::warning", out)
        self.assertIn("#42", out)

    def test_an_open_issue_draws_the_not_closed_advisory(self):
        post = _FakePost([_board_envelope("PVT_1", _full_board_nodes())])
        get = _FakeGet([_issue_record(42)])
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertIn("not closed", out)
        self.assertFalse(
            any("updateProjectV2ItemFieldValue" in q for q in post.queries)
        )

    def test_a_not_planned_closure_writes_nothing(self):
        post = _FakePost([_board_envelope("PVT_1", _full_board_nodes())])
        get = _FakeGet(
            [
                _issue_record(
                    42,
                    closed_at="2026-12-23T18:00:00Z",
                    state_reason="not_planned",
                )
            ]
        )
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertIn("not planned", out)
        self.assertFalse(
            any("updateProjectV2ItemFieldValue" in q for q in post.queries)
        )

    def test_a_missing_estimate_label_writes_nothing(self):
        post = _FakePost([_board_envelope("PVT_1", _full_board_nodes())])
        get = _FakeGet(
            [
                _issue_record(
                    42,
                    body="no label here",
                    closed_at="2026-12-23T18:00:00Z",
                    state_reason="completed",
                )
            ]
        )
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertIn("estimate", out)
        self.assertIn("::warning", out)
        self.assertFalse(
            any("updateProjectV2ItemFieldValue" in q for q in post.queries)
        )

    def test_missing_board_fields_draw_one_advisory_naming_every_gap(self):
        nodes = [
            node
            for node in _full_board_nodes()
            if node["name"] not in ("Start date", "Impl factor")
        ]
        post = _FakePost([_board_envelope("PVT_1", nodes)])
        get = _FakeGet()
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertIn("::warning", out)
        self.assertIn("Start date", out)
        self.assertIn("Impl factor", out)
        self.assertEqual(get.calls, [])

    def test_a_closed_change_with_everything_writes_all_five_values(self):
        post = _FakePost(
            [
                _board_envelope("PVT_1", _full_board_nodes()),
                _empty_items_envelope(),
                _add_item_envelope("ITM_42"),
                _item_fields_envelope(
                    [_date_value("Start date", "2026-12-21")]
                ),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
            ]
        )
        get = _FakeGet(
            [
                _issue_record(
                    42,
                    body="**Estimate:** 4 days unassisted",
                    closed_at="2026-12-23T18:00:00Z",
                    state_reason="completed",
                ),
                [
                    _pull_record(
                        101,
                        "42-apply-add-data-catalog",
                        "2026-12-22T10:00:00Z",
                        merged_at="2026-12-24T10:00:00Z",
                    )
                ],
            ]
        )
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertIn("metrics written for issue #42", out)
        self.assertEqual(
            post.variables[-5:],
            [
                {
                    "projectId": "PVT_1",
                    "itemId": "ITM_42",
                    "fieldId": "F_ESTIMATE",
                    "value": {"number": 4.0},
                },
                {
                    "projectId": "PVT_1",
                    "itemId": "ITM_42",
                    "fieldId": "F_IMPL",
                    "value": {"number": 4.0},
                },
                {
                    "projectId": "PVT_1",
                    "itemId": "ITM_42",
                    "fieldId": "F_DELIVERY",
                    "value": {"number": 2.0},
                },
                {
                    "projectId": "PVT_1",
                    "itemId": "ITM_42",
                    "fieldId": "F_REVIEW",
                    "value": {"number": 2.0},
                },
                {
                    "projectId": "PVT_1",
                    "itemId": "ITM_42",
                    "fieldId": "F_BAND",
                    "value": {"singleSelectOptionId": "F_BAND_opt3"},
                },
            ],
        )

    def test_a_backfilled_start_comes_from_the_earliest_commit(self):
        post = _FakePost(
            [
                _board_envelope("PVT_1", _full_board_nodes()),
                _empty_items_envelope(),
                _add_item_envelope("ITM_42"),
                _item_fields_envelope([]),
                _item_fields_envelope([]),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
            ]
        )
        get = _FakeGet(
            [
                _issue_record(
                    42,
                    body="**Estimate:** 4 days unassisted",
                    closed_at="2026-12-23T18:00:00Z",
                    state_reason="completed",
                ),
                [{"name": "42-add-data-catalog"}],
                [{"commit": {"committer": {"date": "2026-12-20T09:00:00Z"}}}],
                [
                    _pull_record(
                        101,
                        "42-apply-add-data-catalog",
                        "2026-12-22T10:00:00Z",
                        merged_at="2026-12-24T10:00:00Z",
                    )
                ],
            ]
        )
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        set_start = post.variables[-6]
        self.assertEqual(
            set_start,
            {
                "projectId": "PVT_1",
                "itemId": "ITM_42",
                "fieldId": "F_START",
                "value": {"date": "2026-12-20"},
            },
        )
        written = post.variables[-5:]
        # Start backfilled to Sunday 2026-12-20: half-open spans give
        # Sun→Tue (PR open) = Mon only = 1 day → impl 4/1 = 4.0, and
        # Sun→Wed (close) = Mon+Tue = 2 days → delivery 4/2 = 2.0.
        self.assertEqual(
            [v["value"]["number"] for v in written[:3]],
            [4.0, 4.0, 2.0],
        )

    def test_no_start_and_no_branch_writes_nothing(self):
        post = _FakePost(
            [
                _board_envelope("PVT_1", _full_board_nodes()),
                _empty_items_envelope(),
                _add_item_envelope("ITM_42"),
                _item_fields_envelope([]),
            ]
        )
        get = _FakeGet(
            [
                _issue_record(
                    42,
                    body="**Estimate:** 4 days unassisted",
                    closed_at="2026-12-23T18:00:00Z",
                    state_reason="completed",
                ),
                [],
            ]
        )
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertIn("no Start and no issue branch", out)
        self.assertFalse(
            any("updateProjectV2ItemFieldValue" in q for q in post.queries)
        )

    def test_no_merged_apply_pr_writes_only_the_resolvable_values(self):
        post = _FakePost(
            [
                _board_envelope("PVT_1", _full_board_nodes()),
                _empty_items_envelope(),
                _add_item_envelope("ITM_42"),
                _item_fields_envelope(
                    [_date_value("Start date", "2026-12-21")]
                ),
                _mutation_envelope("ITM_42"),
                _mutation_envelope("ITM_42"),
            ]
        )
        get = _FakeGet(
            [
                _issue_record(
                    42,
                    body="**Estimate:** 4 days unassisted",
                    closed_at="2026-12-23T18:00:00Z",
                    state_reason="completed",
                ),
                [
                    _pull_record(
                        100, "42-add-data-catalog", "2026-12-21T09:00:00Z"
                    )
                ],
            ]
        )
        code, out = _drive(
            ["compute", "--issue", "42"], _env(), post=post, get=get
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(post.calls), 6)
        self.assertEqual(
            post.variables[-2:],
            [
                {
                    "projectId": "PVT_1",
                    "itemId": "ITM_42",
                    "fieldId": "F_ESTIMATE",
                    "value": {"number": 4.0},
                },
                {
                    "projectId": "PVT_1",
                    "itemId": "ITM_42",
                    "fieldId": "F_DELIVERY",
                    "value": {"number": 2.0},
                },
            ],
        )


def _measurement_node(number, state="CLOSED", impl_value=None):
    """One node of the sweep's measurements query."""
    values = (
        []
        if impl_value is None
        else [{"field": {"name": "Impl factor"}, "number": impl_value}]
    )
    return {
        "content": {"number": number, "state": state},
        "fieldValues": {"nodes": values},
    }


def _measurements_envelope(nodes):
    """One page of the sweep's measurements query."""
    return {
        "data": {
            "node": {
                "items": {
                    "pageInfo": {"hasNextPage": False, "endCursor": "c"},
                    "nodes": nodes,
                }
            }
        }
    }


def _computed_issue_cans(issue_number, item_id, estimate, start="2026-12-21"):
    """The canned (post, get) sequence for one fully computable issue."""
    post = [
        _empty_items_envelope(),
        _add_item_envelope(item_id),
        _item_fields_envelope([_date_value("Start date", start)]),
    ] + [_mutation_envelope(item_id) for _ in range(5)]
    apply_ref = f"{issue_number}-apply-add-data-catalog"
    get = [
        _issue_record(
            issue_number,
            body=f"**Estimate:** {estimate} days unassisted",
            closed_at="2026-12-23T18:00:00Z",
            state_reason="completed",
        ),
        [
            _pull_record(
                issue_number * 10 + 1,
                apply_ref,
                "2026-12-22T10:00:00Z",
                merged_at="2026-12-24T10:00:00Z",
            )
        ],
    ]
    return post, get


class RunSweepTest(unittest.TestCase):
    def test_a_missing_credential_draws_the_pat_advisory(self):
        code, out = _drive(
            ["sweep"], _no_env(GITHUB_REPOSITORY="dune/hep-metadex")
        )
        self.assertEqual(code, 0)
        self.assertIn("::warning", out)
        self.assertIn("PROJECTS_PAT", out)

    def test_missing_board_fields_draw_the_advisory(self):
        nodes = [
            node
            for node in _full_board_nodes()
            if node["name"] != "Estimate days"
        ]
        post = _FakePost([_board_envelope("PVT_1", nodes)])
        code, out = _drive(["sweep"], _env(), post=post)
        self.assertEqual(code, 0)
        self.assertIn("::warning", out)
        self.assertIn("Estimate days", out)

    def test_the_sweep_remeasures_every_listed_issue(self):
        cans_42 = _computed_issue_cans(42, "ITM_42", 4)
        cans_45 = _computed_issue_cans(45, "ITM_45", 2)
        post = _FakePost(
            [_board_envelope("PVT_1", _full_board_nodes())]
            + [
                _measurements_envelope(
                    [_measurement_node(42), _measurement_node(45)]
                )
            ]
            + cans_42[0]
            + cans_45[0]
        )
        get = _FakeGet(cans_42[1] + cans_45[1])
        code, out = _drive(["sweep"], _env(), post=post, get=get)
        self.assertEqual(code, 0)
        self.assertIn("sweep: 2 measured, 0 skipped", out)
        mutations = [
            call
            for call, query in zip(post.calls, post.queries)
            if "updateProjectV2ItemFieldValue" in query
        ]
        self.assertEqual(len(mutations), 10)
        written_items = {call["payload"]["variables"]["itemId"] for call in mutations}
        self.assertEqual(written_items, {"ITM_42", "ITM_45"})

    def test_one_failing_issue_does_not_stop_the_sweep(self):
        cans_45 = _computed_issue_cans(45, "ITM_45", 2)
        post = _FakePost(
            [_board_envelope("PVT_1", _full_board_nodes())]
            + [
                _measurements_envelope(
                    [_measurement_node(42), _measurement_node(45)]
                )
            ]
            + cans_45[0]
        )
        get = _FakeGet(
            [enhancement_factors.ApiError("HTTP 500: boom")] + cans_45[1]
        )
        code, out = _drive(["sweep"], _env(), post=post, get=get)
        self.assertEqual(code, 0)
        self.assertIn("#42", out)
        self.assertIn("::warning", out)
        self.assertIn("sweep: 1 measured, 1 skipped", out)

    def test_an_empty_worklist_summarizes_zero(self):
        post = _FakePost(
            [
                _board_envelope("PVT_1", _full_board_nodes()),
                _measurements_envelope([]),
            ]
        )
        code, out = _drive(["sweep"], _env(), post=post)
        self.assertEqual(code, 0)
        self.assertIn("sweep: 0 measured, 0 skipped", out)


if __name__ == "__main__":
    unittest.main()
