"""Tests pour viseauoise.dashboard.export_station_quality."""

from datetime import datetime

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
