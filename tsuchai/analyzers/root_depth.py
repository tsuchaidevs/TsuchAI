from __future__ import annotations

import statistics
from typing import Sequence

from tsuchai.models import RootDepthResult, TokenSnapshot


def analyze_root_depth(snapshots: Sequence[TokenSnapshot]) -> RootDepthResult:
    if not snapshots:
        return RootDepthResult(score=0.0, holder_retention=0.0,
                               age_bonus=0.0, stability_ratio=0.0)

    sorted_snaps = sorted(snapshots, key=lambda s: s.timestamp)
    first = sorted_snaps[0]
    latest = sorted_snaps[-1]

    # holder retention: did holder count grow steadily?
    if first.holder_count > 0:
        holder_growth = (latest.holder_count - first.holder_count) / first.holder_count
        holder_retention = min(1.0, max(0.0, holder_growth))
    else:
        holder_retention = 0.0

    # age bonus: older token = deeper roots (caps at 180 days)
    max_age = max(s.age_days for s in sorted_snaps)
    age_bonus = min(1.0, max_age / 180)

    # stability: low variance in holder count growth = stable community
    if len(sorted_snaps) >= 3:
        holder_counts = [s.holder_count for s in sorted_snaps]
        try:
            mean_h = statistics.mean(holder_counts)
            cv = statistics.stdev(holder_counts) / mean_h if mean_h > 0 else 1.0
            stability_ratio = max(0.0, 1.0 - min(1.0, cv))
        except statistics.StatisticsError:
            stability_ratio = 0.5
    else:
        stability_ratio = 0.5

    score = (holder_retention * 40) + (age_bonus * 35) + (stability_ratio * 25)
    score = min(100.0, max(0.0, score * 100))

    return RootDepthResult(
        score=score,
        holder_retention=holder_retention,
        age_bonus=age_bonus,
        stability_ratio=stability_ratio,
    )
