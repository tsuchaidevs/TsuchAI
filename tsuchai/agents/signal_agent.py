from __future__ import annotations

import os
from typing import Optional

from tsuchai.models import GroundReport, TokenSnapshot


class SignalAgent:
    """LLM agent that synthesizes a one-line insight from a GroundReport."""

    SYSTEM_PROMPT = (
        "You are TsuchAI. You read the earth — analyzing the ground truth beneath "
        "Solana meme coins. Given a token's metrics, produce a single actionable insight "
        "in under 25 words. Be direct. No hype. No promises."
    )

    def __init__(self, api_key: Optional[str] = None) -> None:
        self._client = None
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if key:
            try:
                import anthropic
                self._client = anthropic.Anthropic(api_key=key)
            except ImportError:
                pass

    def synthesize(self, report: GroundReport, snapshots: list[TokenSnapshot]) -> str:
        if self._client:
            try:
                return self._llm_synthesize(report)
            except Exception:
                pass
        return self._heuristic_insight(report)

    def _llm_synthesize(self, report: GroundReport) -> str:
        prompt = (
            f"Token: {report.token_ca}\n"
            f"Ground Score: {report.ground_score:.1f}\n"
            f"Earth Class: {report.earth_class.value}\n"
            f"Root Depth: {report.root_depth.score:.1f}\n"
            f"Coherence: {report.coherence.score:.1f} — {report.coherence.summary}\n"
            f"Momentum: {report.momentum.score:.1f} (spikes: {report.momentum.spike_count})\n"
            f"Community Soil: {report.community_soil.score:.1f} "
            f"(organic: {report.community_soil.organic_signal})"
        )
        message = self._client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=64,
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text.strip()

    def _heuristic_insight(self, report: GroundReport) -> str:
        gs = report.ground_score
        ec = report.earth_class.value
        if report.community_soil.organic_signal and gs >= 70:
            return f"{ec}: organic growth detected, foundation appears stable."
        elif report.momentum.spike_count > 2:
            return f"{ec}: multiple pump spikes detected — proceed with caution."
        elif report.coherence.score < 40:
            return f"{ec}: narrative is hype-heavy with low authentic signal."
        elif gs >= 85:
            return f"{ec}: strong ground truth across all dimensions."
        else:
            return f"{ec}: ground score {gs:.0f} — mixed signals present."
