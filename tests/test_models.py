import pytest
from tsuchai.models import (
    EarthClass,
    GroundReport,
    TokenSnapshot,
    classify_earth,
    CoherenceResult,
    MomentumResult,
    RootDepthResult,
    CommunitySoilResult,
)


class TestTokenSnapshot:
    def test_valid_snapshot(self):
        s = TokenSnapshot("CA", 1000.0, 500_000, 1000, 50_000, 0.001, 30.0)
        assert s.token_ca == "CA"
        assert s.market_cap == 500_000

    def test_rejects_negative_market_cap(self):
        with pytest.raises(ValueError):
            TokenSnapshot("CA", 1000.0, -1, 100, 1000, 0.001)

    def test_rejects_negative_holders(self):
        with pytest.raises(ValueError):
            TokenSnapshot("CA", 1000.0, 500_000, -1, 1000, 0.001)

    def test_rejects_negative_volume(self):
        with pytest.raises(ValueError):
            TokenSnapshot("CA", 1000.0, 500_000, 100, -1, 0.001)

    def test_rejects_negative_age(self):
        with pytest.raises(ValueError):
            TokenSnapshot("CA", 1000.0, 500_000, 100, 1000, 0.001, -1)

    def test_zero_values_allowed(self):
        s = TokenSnapshot("CA", 1000.0, 0, 0, 0, 0.0)
        assert s.market_cap == 0

    def test_narratives_default_empty(self):
        s = TokenSnapshot("CA", 1000.0, 500_000, 1000, 50_000, 0.001)
        assert s.narratives == []

    def test_narratives_custom(self):
        s = TokenSnapshot("CA", 1000.0, 500_000, 1000, 50_000, 0.001, narratives=["text"])
        assert len(s.narratives) == 1


class TestClassifyEarth:
    def test_bedrock_at_100(self):
        assert classify_earth(100) == EarthClass.BEDROCK

    def test_bedrock_at_85(self):
        assert classify_earth(85) == EarthClass.BEDROCK

    def test_granite_at_70(self):
        assert classify_earth(70) == EarthClass.GRANITE

    def test_granite_at_84(self):
        assert classify_earth(84) == EarthClass.GRANITE

    def test_clay_at_50(self):
        assert classify_earth(50) == EarthClass.CLAY

    def test_clay_at_69(self):
        assert classify_earth(69) == EarthClass.CLAY

    def test_sand_at_30(self):
        assert classify_earth(30) == EarthClass.SAND

    def test_sand_at_49(self):
        assert classify_earth(49) == EarthClass.SAND

    def test_dust_at_0(self):
        assert classify_earth(0) == EarthClass.DUST

    def test_dust_at_29(self):
        assert classify_earth(29) == EarthClass.DUST


class TestGroundReport:
    def _make_report(self, score: float) -> GroundReport:
        return GroundReport(
            token_ca="TEST",
            ground_score=score,
            earth_class=classify_earth(score),
            root_depth=RootDepthResult(score=score, holder_retention=0.5, age_bonus=0.5, stability_ratio=0.5),
            coherence=CoherenceResult(score=score, pump_signal_count=0, authentic_signal_count=1, noise_ratio=0.0),
            momentum=MomentumResult(score=score, spike_count=0, consistency_rate=0.9, avg_volume_health=0.8),
            community_soil=CommunitySoilResult(score=score, growth_rate=1.0, organic_signal=True, holder_velocity=10.0),
        )

    def test_buildable_bedrock(self):
        r = self._make_report(90)
        assert r.is_buildable is True

    def test_buildable_granite(self):
        r = self._make_report(75)
        assert r.is_buildable is True

    def test_not_buildable_clay(self):
        r = self._make_report(55)
        assert r.is_buildable is False

    def test_not_buildable_dust(self):
        r = self._make_report(10)
        assert r.is_buildable is False

    def test_to_dict_keys(self):
        r = self._make_report(72)
        d = r.to_dict()
        assert "token_ca" in d
        assert "ground_score" in d
        assert "earth_class" in d
        assert "breakdown" in d
        assert "is_buildable" in d

    def test_to_dict_breakdown_keys(self):
        r = self._make_report(72)
        bd = r.to_dict()["breakdown"]
        assert all(k in bd for k in ["root_depth", "coherence", "momentum", "community_soil"])
