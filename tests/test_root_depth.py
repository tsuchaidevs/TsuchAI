import pytest
from tests.conftest import make_snapshot
from tsuchai.analyzers.root_depth import analyze_root_depth


class TestRootDepth:
    def test_empty_returns_zeros(self):
        r = analyze_root_depth([])
        assert r.score == 0.0
        assert r.holder_retention == 0.0

    def test_single_snapshot(self):
        r = analyze_root_depth([make_snapshot()])
        assert 0 <= r.score <= 100

    def test_growing_holders_boost_score(self):
        low = [make_snapshot(holders=1000)]
        growing = [
            make_snapshot(days_offset=0, holders=1000),
            make_snapshot(days_offset=7, holders=1500),
            make_snapshot(days_offset=14, holders=2000),
        ]
        r_low = analyze_root_depth(low)
        r_growing = analyze_root_depth(growing)
        assert r_growing.score >= r_low.score

    def test_older_token_has_higher_age_bonus(self):
        young = [make_snapshot(age_days=5)]
        old = [make_snapshot(age_days=180)]
        r_young = analyze_root_depth(young)
        r_old = analyze_root_depth(old)
        assert r_old.age_bonus > r_young.age_bonus

    def test_age_bonus_caps_at_1(self):
        ancient = [make_snapshot(age_days=365)]
        r = analyze_root_depth(ancient)
        assert r.age_bonus <= 1.0

    def test_score_bounds(self, steady_snapshots):
        r = analyze_root_depth(steady_snapshots)
        assert 0 <= r.score <= 100

    def test_stability_range(self, steady_snapshots):
        r = analyze_root_depth(steady_snapshots)
        assert 0 <= r.stability_ratio <= 1

    def test_shrinking_holders_low_retention(self):
        snaps = [
            make_snapshot(days_offset=0, holders=5000),
            make_snapshot(days_offset=7, holders=3000),
            make_snapshot(days_offset=14, holders=1000),
        ]
        r = analyze_root_depth(snaps)
        assert r.holder_retention == 0.0  # clamped at 0

    def test_retention_capped_at_1(self):
        snaps = [
            make_snapshot(days_offset=0, holders=100),
            make_snapshot(days_offset=30, holders=10000),
        ]
        r = analyze_root_depth(snaps)
        assert r.holder_retention <= 1.0

    def test_timestamp_order_independent(self):
        snaps_fwd = [
            make_snapshot(days_offset=0, holders=1000),
            make_snapshot(days_offset=10, holders=1200),
        ]
        snaps_rev = list(reversed(snaps_fwd))
        r1 = analyze_root_depth(snaps_fwd)
        r2 = analyze_root_depth(snaps_rev)
        assert abs(r1.score - r2.score) < 0.001
