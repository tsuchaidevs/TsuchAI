import pytest
from tests.conftest import make_snapshot
from tsuchai.engine import TsuchEngine
from tsuchai.models import EarthClass, GroundReport


@pytest.fixture
def engine():
    return TsuchEngine(api_key=None)


@pytest.fixture
def multi_snapshots():
    return [
        make_snapshot(days_offset=i, holders=1000 + i * 20, volume=60_000,
                      price=0.001 + i * 0.00002, age_days=30 + i,
                      narratives=["LP locked. Audited. Community driven."])
        for i in range(8)
    ]


class TestTsuchEngine:
    def test_analyze_returns_ground_report(self, engine, multi_snapshots):
        r = engine.analyze("tokenCA_1", multi_snapshots)
        assert isinstance(r, GroundReport)

    def test_analyze_score_in_range(self, engine, multi_snapshots):
        r = engine.analyze("tokenCA_2", multi_snapshots)
        assert 0 <= r.ground_score <= 100

    def test_analyze_has_earth_class(self, engine, multi_snapshots):
        r = engine.analyze("tokenCA_3", multi_snapshots)
        assert isinstance(r.earth_class, EarthClass)

    def test_raises_on_empty_snapshots(self, engine):
        with pytest.raises(ValueError):
            engine.analyze("tokenCA_empty", [])

    def test_cache_returns_same_result(self, engine, multi_snapshots):
        r1 = engine.analyze("tokenCA_cache", multi_snapshots)
        r2 = engine.analyze("tokenCA_cache", multi_snapshots)
        assert r1.ground_score == r2.ground_score

    def test_authentic_token_scores_higher_than_pump(self, engine):
        authentic_snaps = [
            make_snapshot(days_offset=i, holders=1000 + i * 30, volume=80_000,
                          price=0.001 + i * 0.00005, age_days=60 + i,
                          narratives=["LP locked. Audited. Team doxxed. DAO. Roadmap."])
            for i in range(10)
        ]
        pump_snaps = [
            make_snapshot(days_offset=i, holders=500, volume=10_000,
                          price=[0.001, 0.005, 0.0008, 0.003, 0.0005][i % 5],
                          age_days=1,
                          narratives=["🚀🚀 100x ape now moon gem no rug guaranteed"])
            for i in range(5)
        ]
        r_auth = engine.analyze("auth_token", authentic_snaps)
        r_pump = engine.analyze("pump_token", pump_snaps)
        assert r_auth.ground_score > r_pump.ground_score

    def test_batch_analyze_returns_all(self, engine, multi_snapshots):
        tokens = {"tkA": multi_snapshots, "tkB": multi_snapshots[:3]}
        results = engine.batch_analyze(tokens)
        assert len(results) == 2
        assert "tkA" in results
        assert "tkB" in results

    def test_rank_sorted_descending(self, engine):
        snap_high = [
            make_snapshot(days_offset=i, holders=2000 + i * 50, volume=100_000,
                          age_days=90 + i,
                          narratives=["LP locked audited doxxed governance roadmap"])
            for i in range(8)
        ]
        snap_low = [
            make_snapshot(days_offset=i, holders=100, volume=500, age_days=1,
                          narratives=["🚀🚀🚀 ape now 100x moon"])
            for i in range(3)
        ]
        ranked = engine.rank({"high": snap_high, "low": snap_low})
        scores = [r.ground_score for _, r in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_report_has_insight(self, engine, multi_snapshots):
        r = engine.analyze("insight_token", multi_snapshots)
        assert len(r.llm_insight) > 0

    def test_to_dict_complete(self, engine, multi_snapshots):
        r = engine.analyze("dict_token", multi_snapshots)
        d = r.to_dict()
        assert d["token_ca"] == "dict_token"
        assert isinstance(d["ground_score"], float)
        assert d["earth_class"] in [e.value for e in EarthClass]
