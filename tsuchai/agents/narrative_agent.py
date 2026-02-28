from __future__ import annotations

import os
from typing import Optional

from tsuchai.models import CoherenceResult
from tsuchai.analyzers.coherence import analyze_coherence


class NarrativeAgent:
    """LLM-powered narrative authenticity analyzer with heuristic fallback."""

    SYSTEM_PROMPT = (
        "You are TsuchAI's narrative oracle. Your role is to detect whether a Solana "
        "meme coin's narrative is genuinely grounded or built on hype. "
        "Analyze the provided narratives and return a JSON object with keys: "
        "'authenticity_score' (0-100), 'pump_indicators' (list of strings), "
        "'authentic_indicators' (list of strings), 'verdict' (one sentence)."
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

    def analyze(self, narratives: list[str]) -> CoherenceResult:
        if self._client and narratives:
            try:
                return self._llm_analyze(narratives)
            except Exception:
                pass
        return analyze_coherence(narratives)

    def _llm_analyze(self, narratives: list[str]) -> CoherenceResult:
        import json

        combined = "\n---\n".join(narratives[:10])
        message = self._client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=512,
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"Analyze these narratives:\n{combined}"}],
        )

        raw = message.content[0].text
        try:
            start = raw.find("{")
            end = raw.rfind("}") + 1
            data = json.loads(raw[start:end])
            llm_score = float(data.get("authenticity_score", 50))
            pump = data.get("pump_indicators", [])
            authentic = data.get("authentic_indicators", [])
            verdict = data.get("verdict", "")
        except (json.JSONDecodeError, ValueError, KeyError):
            return analyze_coherence(narratives)

        heuristic = analyze_coherence(narratives)
        blended_score = (llm_score * 0.6) + (heuristic.score * 0.4)

        return CoherenceResult(
            score=round(blended_score, 2),
            pump_signal_count=len(pump) + heuristic.pump_signal_count,
            authentic_signal_count=len(authentic) + heuristic.authentic_signal_count,
            noise_ratio=heuristic.noise_ratio,
            summary=verdict or heuristic.summary,
        )
