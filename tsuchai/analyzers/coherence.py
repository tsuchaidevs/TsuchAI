from __future__ import annotations

import re
import statistics
from typing import Sequence

from tsuchai.models import CoherenceResult

_PUMP_PATTERNS = [
    r"\b(100x|1000x|10000x)\b",
    r"\b(moon|moonshot|mooning)\b",
    r"\b(ape|aping)\s*(in|now|fast)\b",
    r"\b(gem|hidden\s*gem|undervalued\s*gem)\b",
    r"🚀{2,}",
    r"💎{2,}",
    r"\b(next\s+shib|next\s+doge|next\s+pepe)\b",
    r"\b(last\s+chance|buy\s+now|don'?t\s+miss)\b",
    r"\b(guaranteed|safe|no\s+rug)\b",
    r"\bfomo\b",
]

_AUTHENTIC_PATTERNS = [
    r"\b(lp\s+locked|liquidity\s+locked)\b",
    r"\b(audit(ed)?|contract\s+audit)\b",
    r"\b(doxx(ed)?|team\s+doxxed)\b",
    r"\b(utility|use\s+case|real\s+world)\b",
    r"\b(community\s+driven|dao|governance)\b",
    r"\b(roadmap|whitepaper|tokenomics)\b",
    r"\b(burned|burn\s+mechanism)\b",
    r"\b(open\s+source|github|verified)\b",
]

_PUMP_RE = [re.compile(p, re.IGNORECASE) for p in _PUMP_PATTERNS]
_AUTH_RE = [re.compile(p, re.IGNORECASE) for p in _AUTHENTIC_PATTERNS]


def _count_matches(text: str, patterns: list[re.Pattern]) -> int:
    return sum(1 for p in patterns if p.search(text))


def analyze_coherence(narratives: Sequence[str]) -> CoherenceResult:
    if not narratives:
        return CoherenceResult(score=50.0, pump_signal_count=0,
                               authentic_signal_count=0, noise_ratio=0.5,
                               summary="No narratives provided")

    pump_counts = [_count_matches(n, _PUMP_RE) for n in narratives]
    auth_counts = [_count_matches(n, _AUTH_RE) for n in narratives]

    total_pump = sum(pump_counts)
    total_auth = sum(auth_counts)
    total_signals = total_pump + total_auth

    if total_signals == 0:
        noise_ratio = 0.5
        base_score = 50.0
    else:
        noise_ratio = total_pump / total_signals
        base_score = (1 - noise_ratio) * 100

    # consistency bonus: less variance = more coherent narrative
    if len(narratives) > 1:
        auth_ratios = [
            a / (a + p + 1e-9) for a, p in zip(auth_counts, pump_counts)
        ]
        try:
            variance = statistics.stdev(auth_ratios)
            consistency_bonus = max(0, 10 * (1 - variance * 2))
        except statistics.StatisticsError:
            consistency_bonus = 0
    else:
        consistency_bonus = 0

    score = min(100.0, max(0.0, base_score + consistency_bonus))

    if score >= 70:
        summary = "Narrative appears authentic with real utility signals"
    elif score >= 40:
        summary = "Mixed signals — some hype language detected"
    else:
        summary = "High pump language density — narrative lacks substance"

    return CoherenceResult(
        score=score,
        pump_signal_count=total_pump,
        authentic_signal_count=total_auth,
        noise_ratio=noise_ratio,
        summary=summary,
    )
