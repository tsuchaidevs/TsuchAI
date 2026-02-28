from __future__ import annotations

import statistics
from typing import Optional, Sequence

from tsuchai.agents.narrative_agent import NarrativeAgent
from tsuchai.agents.signal_agent import SignalAgent
from tsuchai.analyzers import (
    analyze_coherence,
    analyze_community_soil,
    analyze_momentum,
    analyze_root_depth,
)
from tsuchai.models import (
    EarthClass,
    GroundReport,
    TokenSnapshot,
    classify_earth,
)
from tsuchai.utils.cache import SimpleCache
from tsuchai.utils.logger import get_logger

logger = get_logger(__name__)

_WEIGHTS = {
    "root_depth": 0.30,
    "coherence": 0.25,
    "momentum": 0.25,
    "community_soil": 0.20,
}


class TsuchEngine:
    """Core TsuchAI analysis engine. Reads the earth beneath Solana meme coins."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self._narrative_agent = NarrativeAgent(api_key=api_key)
        self._signal_agent = SignalAgent(api_key=api_key)
        self._cache = SimpleCache()

    def analyze(
        self,
        token_ca: str,
        snapshots: Sequence[TokenSnapshot],
    ) -> GroundReport:
        cache_key = f"{token_ca}:{len(snapshots)}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        if not snapshots:
            raise ValueError("At least one snapshot is required")

        sorted_snaps = sorted(snapshots, key=lambda s: s.timestamp)
        all_narratives = [n for s in sorted_snaps for n in s.narratives]

        root_result = analyze_root_depth(sorted_snaps)
        coherence_result = self._narrative_agent.analyze(all_narratives)
        momentum_result = analyze_momentum(sorted_snaps)
        soil_result = analyze_community_soil(sorted_snaps)

        ground_score = (
            root_result.score * _WEIGHTS["root_depth"]
            + coherence_result.score * _WEIGHTS["coherence"]
            + momentum_result.score * _WEIGHTS["momentum"]
            + soil_result.score * _WEIGHTS["community_soil"]
        )
        ground_score = round(min(100.0, max(0.0, ground_score)), 2)
        earth_class = classify_earth(ground_score)

        report = GroundReport(
            token_ca=token_ca,
            ground_score=ground_score,
            earth_class=earth_class,
            root_depth=root_result,
            coherence=coherence_result,
            momentum=momentum_result,
            community_soil=soil_result,
        )

        report.llm_insight = self._signal_agent.synthesize(report, list(sorted_snaps))
        self._cache.set(cache_key, report)

        logger.info(
            "analyzed %s → %s (%.1f)", token_ca[:8], earth_class.value, ground_score
        )
        return report

    def batch_analyze(
        self,
        tokens: dict[str, Sequence[TokenSnapshot]],
    ) -> dict[str, GroundReport]:
        results = {}
        for ca, snaps in tokens.items():
            try:
                results[ca] = self.analyze(ca, snaps)
            except Exception as exc:
                logger.warning("failed to analyze %s: %s", ca, exc)
        return results

    def rank(
        self,
        tokens: dict[str, Sequence[TokenSnapshot]],
    ) -> list[tuple[str, GroundReport]]:
        reports = self.batch_analyze(tokens)
        return sorted(reports.items(), key=lambda x: x[1].ground_score, reverse=True)
