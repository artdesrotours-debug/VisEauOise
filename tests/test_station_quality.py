"""Tests pour viseauoise.dashboard.export_station_quality."""

from datetime import datetime, timedelta as _td

import pytest

from viseauoise.dashboard.export_station_quality import (
    WEIGHTS,
    score_volume,
    score_coverage,
    score_recency,
    score_regularity,
    score_depth,
    composite_score,
    grade_from_score,
    stars_from_score,
    color_from_score,
)


class TestWeights:
    def test_weights_sum_to_one(self):
        assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9

    def test_weights_keys(self):
        assert set(WEIGHTS) == {"volume", "coverage", "recency", "regularity", "depth"}


class TestScoreVolume:
    @pytest.mark.parametrize("n,expected", [
        (0, 0), (50, 0), (99, 0),
        (100, 25), (300, 25), (499, 25),
        (500, 50), (1999, 50),
        (2000, 75), (4999, 75),
        (5000, 100), (10000, 100),
    ])
    def test_volume_boundaries(self, n, expected):
        assert score_volume(n) == expected


class TestScoreCoverage:
    @pytest.mark.parametrize("n,expected", [
        (0, 0), (3, 0), (4, 0),
        (5, 30), (7, 30), (9, 30),
        (10, 60), (15, 60), (19, 60),
        (20, 85), (25, 85), (29, 85),
        (30, 100), (32, 100),
    ])
    def test_coverage_boundaries(self, n, expected):
        assert score_coverage(n) == expected


class TestScoreRecency:
    def _days_ago(self, days):
        return datetime(2026, 4, 21) - _td(days)

    @pytest.mark.parametrize("days_ago,expected", [
        (0, 100), (30, 100), (179, 100),
        (180, 90), (300, 90), (364, 90),
        (365, 70), (500, 70), (729, 70),
        (730, 40), (1500, 40), (1824, 40),
        (1825, 0), (3650, 0),
    ])
    def test_recency_boundaries(self, days_ago, expected):
        today = datetime(2026, 4, 21)
        last = today - _td(days_ago)
        assert score_recency(last, today) == expected

    def test_recency_none_returns_zero(self):
        assert score_recency(None, datetime(2026, 4, 21)) == 0


class TestScoreRegularity:
    @pytest.mark.parametrize("active,total,expected", [
        (0, 10, 0),
        (1, 10, 0),    # 10%
        (2, 10, 40),   # 20%
        (3, 10, 40),   # 30%
        (4, 10, 70),   # 40%
        (5, 10, 70),   # 50%
        (6, 10, 100),  # 60%
        (10, 10, 100),
    ])
    def test_regularity_boundaries(self, active, total, expected):
        assert score_regularity(active, total) == expected

    def test_regularity_zero_total(self):
        assert score_regularity(0, 0) == 0


class TestScoreDepth:
    @pytest.mark.parametrize("years,expected", [
        (0, 0), (0.5, 0), (0.99, 0),
        (1, 30), (2, 30), (2.99, 30),
        (3, 70), (5, 70), (9.99, 70),
        (10, 100), (20, 100),
    ])
    def test_depth_boundaries(self, years, expected):
        assert score_depth(years) == expected
