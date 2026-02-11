from __future__ import annotations

import statistics
from typing import Sequence

from tsuchai.models import CommunitySoilResult, TokenSnapshot


def analyze_community_soil(snapshots: Sequence[TokenSnapshot]) -> CommunitySoilResult:
    if not snapshots:
        return CommunitySoilResult(
            score=0.0, growth_rate=0.0, organic_signal=False, holder_velocity=0.0
        )

    sorted_snaps = sorted(snapshots, key=lambda s: s.timestamp)
    first = sorted_snaps[0]
    latest = sorted_snaps[-1]

    # daily holder growth rate
    elapsed_days = max(1.0, (latest.timestamp - first.timestamp) / 86400)
    if first.holder_count > 0:
        total_growth = (latest.holder_count - first.holder_count) / first.holder_count
        growth_rate = total_growth / elapsed_days * 100  # percent per day
    else:
        growth_rate = 0.0

    # holder velocity: new holders per snapshot interval
    if len(sorted_snaps) >= 2:
        deltas = [
            sorted_snaps[i].holder_count - sorted_snaps[i - 1].holder_count
            for i in range(1, len(sorted_snaps))
        ]
        holder_velocity = statistics.mean(deltas) if deltas else 0.0
    else:
        holder_velocity = 0.0

    # organic signal: growth rate between 0.5-5% per day is organic
    # Too fast = bot farming, too slow = dying
    organic_signal = 0.3 <= growth_rate <= 8.0

    # score: reward steady growth in the organic range
    if growth_rate <= 0:
        growth_score = 0.0
    elif growth_rate <= 1.0:
        growth_score = growth_rate * 50  # ramp up to 50
    elif growth_rate <= 3.0:
        growth_score = 50 + (growth_rate - 1.0) * 20  # 50-90
    elif growth_rate <= 8.0:
        growth_score = 90 - (growth_rate - 3.0) * 6  # 90-60 (still organic but cooling)
    else:
        # suspicious velocity — might be bots
        growth_score = max(0, 60 - (growth_rate - 8.0) * 10)

    velocity_bonus = min(10.0, abs(holder_velocity) / 100) if organic_signal else 0
    score = min(100.0, max(0.0, growth_score + velocity_bonus))

    return CommunitySoilResult(
        score=score,
        growth_rate=round(growth_rate, 4),
        organic_signal=organic_signal,
        holder_velocity=round(holder_velocity, 2),
    )
