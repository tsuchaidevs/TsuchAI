import pytest
from tests.conftest import make_snapshot
from tsuchai.analyzers.momentum import analyze_momentum


class TestMomentum:
    def test_single_snapshot_returns_neutral(self):
        r = analyze_momentum([make_snapshot()])
        assert r.score == 50.0
        assert r.spike_count == 0

    def test_empty_returns_neutral(self):
        r = analyze_momentum([])
        assert r.score == 50.0

    def test_steady_prices_no_spikes(self, steady_snapshots):
        r = analyze_momentum(steady_snapshots)
        assert r.spike_count == 0

    def test_pump_dump_detects_spikes(self, pump_dump_snapshots):
        r = analyze_momentum(pump_dump_snapshots)
        assert r.spike_count >= 1

    def test_spike_reduces_score(self, steady_snapshots, pump_dump_snapshots):
        steady_r = analyze_momentum(steady_snapshots)
        pump_r = analyze_momentum(pump_dump_snapshots)
        assert steady_r.score > pump_r.score

    def test_score_bounds(self, steady_snapshots, pump_dump_snapshots):
        for snaps in [steady_snapshots, pump_dump_snapshots, []]:
            r = analyze_momentum(snaps)
            assert 0 <= r.score <= 100

    def test_high_consistent_volume_improves_score(self):
        snaps = [
            make_snapshot(days_offset=i, volume=100_000, price=0.001 + i * 0.00001)
            for i in range(10)
        ]
        r = analyze_momentum(snaps)
        assert r.avg_volume_health >= 1.0

    def test_low_volume_reduces_health(self):
        snaps = [make_snapshot(days_offset=i, volume=1_000) for i in range(5)]
        r = analyze_momentum(snaps)
        assert r.avg_volume_health < 0.1

    def test_consistency_rate_range(self, steady_snapshots):
        r = analyze_momentum(steady_snapshots)
        assert 0 <= r.consistency_rate <= 1

    def test_sorted_by_timestamp(self):
        snaps = [
            make_snapshot(days_offset=5, price=0.002),
            make_snapshot(days_offset=0, price=0.001),
            make_snapshot(days_offset=10, price=0.0021),
        ]
        r = analyze_momentum(snaps)
        assert r.spike_count == 0
