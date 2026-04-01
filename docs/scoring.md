# TsuchAI Scoring Methodology

## Ground Score

The Ground Score is a weighted composite of four metrics, each normalized to 0–100:

```
ground_score = (root_depth × 0.30) + (coherence × 0.25) + (momentum × 0.25) + (community_soil × 0.20)
```

### Why these weights?

- **Root Depth (30%)** — The most predictive metric. Tokens that retain holders over time and have real age are statistically harder to rug.
- **Coherence (25%)** — Narrative quality separates projects from pump-and-dumps. High-noise narratives correlate strongly with short-lived tokens.
- **Momentum (25%)** — Spike-free volume growth signals organic trading, not wash trading or orchestrated pumps.
- **Community Soil (20%)** — Organic holder velocity in the 0.3–8% per day range is the signal. Too fast = bots. Too slow = dead.

## Earth Classification

| Class | Score Range | Interpretation |
|-------|------------|----------------|
| BEDROCK | 85–100 | Unshakeable foundation — all dimensions strong |
| GRANITE | 70–84 | Solid and stable — minor weaknesses acceptable |
| CLAY | 50–69 | Workable but soft — due diligence required |
| SAND | 30–49 | Shifting ground — high risk |
| DUST | 0–29 | Blowing in the wind — avoid |

## Individual Metrics

### Root Depth

```python
score = (holder_retention × 40) + (age_bonus × 35) + (stability_ratio × 25)

holder_retention = clamp((latest_holders - first_holders) / first_holders, 0, 1)
age_bonus = min(1.0, max_age_days / 180)
stability_ratio = 1 - clamp(holder_count_cv, 0, 1)
```

### Narrative Coherence

Pattern-based: counts authentic signals (LP locked, audited, doxxed, DAO, roadmap, burned, open-source) vs pump signals (100x, moon, ape now, hidden gem, FOMO, guaranteed).

```python
noise_ratio = pump_signals / (pump_signals + authentic_signals)
base_score = (1 - noise_ratio) × 100
```

When `ANTHROPIC_API_KEY` is set, a Claude Haiku call blends in LLM judgment (60% LLM, 40% heuristic).

### Momentum

Detects pump-dump spikes: price up >40% then down >25% in consecutive intervals.

```python
score = (consistency_rate × 60) + (avg_volume_health × 40) - (spike_count × 12)
```

### Community Soil

Organic growth window: 0.3–8% per day holder growth.

```python
growth_rate = ((latest_holders - first_holders) / first_holders) / elapsed_days × 100
organic_signal = 0.3 ≤ growth_rate ≤ 8.0
```
