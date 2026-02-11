from __future__ import annotations

import statistics
from typing import Sequence

from tsuchai.models import MomentumResult, TokenSnapshot


def analyze_momentum(snapshots: Sequence[TokenSnapshot]) -> MomentumResult:
    if len(snapshots) < 2:
        return MomentumResult(
            score=50.0, spike_count=0, consistency_rate=1.0, avg_volume_health=0.5
        )

    sorted_snaps = sorted(snapshots, key=lambda s: s.timestamp)
    prices = [s.price_usd for s in sorted_snaps]
    volumes = [s.volume_24h for s in sorted_snaps]

    # detect price spikes: up >40% then down >25% in consecutive windows
    spike_count = 0
    for i in range(1, len(prices) - 1):
        if prices[i - 1] == 0:
            continue
        up_pct = (prices[i] - prices[i - 1]) / prices[i - 1]
        down_pct = (prices[i] - prices[i + 1]) / prices[i] if prices[i] > 0 else 0
        if up_pct > 0.40 and down_pct > 0.25:
            spike_count += 1

    # volume consistency: low coefficient of variation = consistent
    nonzero_vols = [v for v in volumes if v > 0]
    if len(nonzero_vols) >= 2:
        try:
            vol_cv = statistics.stdev(nonzero_vols) / statistics.mean(nonzero_vols)
            consistency_rate = max(0.0, 1.0 - min(1.0, vol_cv / 2))
        except statistics.StatisticsError:
            consistency_rate = 0.5
    else:
        consistency_rate = 0.5

    # volume health: average daily volume relative to a 50k baseline
    avg_vol = statistics.mean(volumes) if volumes else 0
    avg_volume_health = min(1.0, avg_vol / 50_000) if avg_vol > 0 else 0.0

    penalty_per_spike = 12
    spike_penalty = spike_count * penalty_per_spike

    base_score = (consistency_rate * 60) + (avg_volume_health * 40)
    score = max(0.0, min(100.0, base_score - spike_penalty))

    return MomentumResult(
        score=score,
        spike_count=spike_count,
        consistency_rate=consistency_rate,
        avg_volume_health=avg_volume_health,
    )
