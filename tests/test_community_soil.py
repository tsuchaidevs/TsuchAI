import pytest
from tests.conftest import make_snapshot
from tsuchai.analyzers.community_soil import analyze_community_soil


class TestCommunitySoil:
    def test_empty_returns_zeros(self):
        r = analyze_community_soil([])
        assert r.score == 0.0
        assert r.organic_signal is False

    def test_single_snapshot(self):
        r = analyze_community_soil([make_snapshot()])
        assert 0 <= r.score <= 100

    def test_organic_growth_rate_detected(self):
        snaps = [
            make_snapshot(days_offset=0, holders=1000),
            make_snapshot(days_offset=10, holders=1200),  # 2% per day = organic
        ]
        r = analyze_community_soil(snaps)
        assert r.organic_signal is True

    def test_no_growth_is_inorganic(self):
        snaps = [
            make_snapshot(days_offset=0, holders=1000),
            make_snapshot(days_offset=10, holders=1000),
        ]
        r = analyze_community_soil(snaps)
        assert r.organic_signal is False

    def test_explosive_growth_flagged(self):
        snaps = [
            make_snapshot(days_offset=0, holders=100),
            make_snapshot(days_offset=1, holders=10000),  # 9900% per day — suspicious
        ]
        r = analyze_community_soil(snaps)
        assert r.organic_signal is False

    def test_steady_growth_scores_high(self, steady_snapshots):
        r = analyze_community_soil(steady_snapshots)
        assert r.score > 0

    def test_score_bounds(self, steady_snapshots):
        r = analyze_community_soil(steady_snapshots)
        assert 0 <= r.score <= 100

    def test_growth_rate_positive_when_growing(self):
        snaps = [
            make_snapshot(days_offset=0, holders=1000),
            make_snapshot(days_offset=5, holders=1500),
        ]
        r = analyze_community_soil(snaps)
        assert r.growth_rate > 0

    def test_holder_velocity_positive_when_growing(self):
        snaps = [
            make_snapshot(days_offset=0, holders=1000),
            make_snapshot(days_offset=5, holders=1200),
        ]
        r = analyze_community_soil(snaps)
        assert r.holder_velocity > 0

    def test_shrinking_community_low_score(self):
        snaps = [
            make_snapshot(days_offset=0, holders=5000),
            make_snapshot(days_offset=10, holders=2000),
        ]
        r = analyze_community_soil(snaps)
        assert r.score < 30
