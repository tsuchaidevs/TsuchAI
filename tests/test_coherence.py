import pytest
from tsuchai.analyzers.coherence import analyze_coherence


class TestCoherence:
    def test_empty_narratives_returns_neutral(self):
        r = analyze_coherence([])
        assert r.score == 50.0
        assert r.noise_ratio == 0.5

    def test_authentic_scores_higher_than_pump(self, authentic_narratives, pump_narratives):
        auth = analyze_coherence(authentic_narratives)
        pump = analyze_coherence(pump_narratives)
        assert auth.score > pump.score

    def test_pump_has_high_noise_ratio(self, pump_narratives):
        r = analyze_coherence(pump_narratives)
        assert r.noise_ratio > 0.5
        assert r.pump_signal_count > r.authentic_signal_count

    def test_authentic_has_low_noise_ratio(self, authentic_narratives):
        r = analyze_coherence(authentic_narratives)
        assert r.noise_ratio < 0.5

    def test_score_between_0_and_100(self):
        for texts in [
            ["🚀🚀🚀 ape now 100x moon gem!!!! 💎💎💎 last chance fomo"],
            ["LP locked. Audited. Doxxed. DAO governance. Roadmap published."],
            [],
            ["random text with no crypto signals whatsoever"],
        ]:
            r = analyze_coherence(texts)
            assert 0 <= r.score <= 100

    def test_pure_pump_score_low(self):
        texts = ["🚀🚀🚀 100x gem ape now moon 💎💎💎 fomo guaranteed safe no rug"]
        r = analyze_coherence(texts)
        assert r.score < 50

    def test_pure_authentic_score_high(self):
        texts = [
            "LP locked 1 year. Audited contract. Team doxxed. "
            "DAO governance. Roadmap verified. Tokens burned. Open source."
        ]
        r = analyze_coherence(texts)
        assert r.score > 60

    def test_single_narrative(self):
        r = analyze_coherence(["LP locked and audited"])
        assert r.score > 50

    def test_summary_present(self, authentic_narratives):
        r = analyze_coherence(authentic_narratives)
        assert len(r.summary) > 0

    def test_mixed_narratives_between_extremes(self, authentic_narratives, pump_narratives):
        mixed = authentic_narratives + pump_narratives
        auth_r = analyze_coherence(authentic_narratives)
        pump_r = analyze_coherence(pump_narratives)
        mixed_r = analyze_coherence(mixed)
        assert pump_r.score <= mixed_r.score <= auth_r.score
