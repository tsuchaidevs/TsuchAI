import pytest
from tsuchai.models import EarthClass, classify_earth


class TestEarthClassification:
    @pytest.mark.parametrize("score,expected", [
        (100, EarthClass.BEDROCK),
        (92, EarthClass.BEDROCK),
        (85, EarthClass.BEDROCK),
        (84.9, EarthClass.GRANITE),
        (77, EarthClass.GRANITE),
        (70, EarthClass.GRANITE),
        (69.9, EarthClass.CLAY),
        (60, EarthClass.CLAY),
        (50, EarthClass.CLAY),
        (49.9, EarthClass.SAND),
        (40, EarthClass.SAND),
        (30, EarthClass.SAND),
        (29.9, EarthClass.DUST),
        (15, EarthClass.DUST),
        (0, EarthClass.DUST),
    ])
    def test_boundary_values(self, score, expected):
        assert classify_earth(score) == expected

    def test_earth_class_values(self):
        assert EarthClass.BEDROCK.value == "BEDROCK"
        assert EarthClass.GRANITE.value == "GRANITE"
        assert EarthClass.CLAY.value == "CLAY"
        assert EarthClass.SAND.value == "SAND"
        assert EarthClass.DUST.value == "DUST"

    def test_all_5_levels_reachable(self):
        scores = [95, 75, 60, 40, 10]
        classes = {classify_earth(s) for s in scores}
        assert len(classes) == 5

    def test_ordering_consistent(self):
        scores = [10, 35, 55, 75, 90]
        classes = [classify_earth(s) for s in scores]
        expected = [EarthClass.DUST, EarthClass.SAND, EarthClass.CLAY,
                    EarthClass.GRANITE, EarthClass.BEDROCK]
        assert classes == expected
