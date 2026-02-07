from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class EarthClass(str, Enum):
    BEDROCK = "BEDROCK"   # 85-100 — unshakeable foundation
    GRANITE = "GRANITE"   # 70-84  — solid and stable
    CLAY = "CLAY"         # 50-69  — workable but soft
    SAND = "SAND"         # 30-49  — shifting ground
    DUST = "DUST"         # 0-29   — blowing in the wind


@dataclass
class TokenSnapshot:
    token_ca: str
    timestamp: float
    market_cap: float
    holder_count: int
    volume_24h: float
    price_usd: float
    age_days: float = 0.0
    narratives: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.market_cap < 0:
            raise ValueError("market_cap must be non-negative")
        if self.holder_count < 0:
            raise ValueError("holder_count must be non-negative")
        if self.volume_24h < 0:
            raise ValueError("volume_24h must be non-negative")
        if self.age_days < 0:
            raise ValueError("age_days must be non-negative")


@dataclass
class RootDepthResult:
    score: float          # 0-100
    holder_retention: float
    age_bonus: float
    stability_ratio: float


@dataclass
class CoherenceResult:
    score: float          # 0-100
    pump_signal_count: int
    authentic_signal_count: int
    noise_ratio: float
    summary: str = ""


@dataclass
class MomentumResult:
    score: float          # 0-100
    spike_count: int
    consistency_rate: float
    avg_volume_health: float


@dataclass
class CommunitySoilResult:
    score: float          # 0-100
    growth_rate: float    # % per day
    organic_signal: bool
    holder_velocity: float


@dataclass
class GroundReport:
    token_ca: str
    ground_score: float
    earth_class: EarthClass
    root_depth: RootDepthResult
    coherence: CoherenceResult
    momentum: MomentumResult
    community_soil: CommunitySoilResult
    analyzed_at: float = field(default_factory=time.time)
    llm_insight: str = ""

    @property
    def is_buildable(self) -> bool:
        return self.earth_class in (EarthClass.BEDROCK, EarthClass.GRANITE)

    def to_dict(self) -> dict:
        return {
            "token_ca": self.token_ca,
            "ground_score": round(self.ground_score, 2),
            "earth_class": self.earth_class.value,
            "is_buildable": self.is_buildable,
            "breakdown": {
                "root_depth": round(self.root_depth.score, 2),
                "coherence": round(self.coherence.score, 2),
                "momentum": round(self.momentum.score, 2),
                "community_soil": round(self.community_soil.score, 2),
            },
            "llm_insight": self.llm_insight,
        }


def classify_earth(ground_score: float) -> EarthClass:
    if ground_score >= 85:
        return EarthClass.BEDROCK
    elif ground_score >= 70:
        return EarthClass.GRANITE
    elif ground_score >= 50:
        return EarthClass.CLAY
    elif ground_score >= 30:
        return EarthClass.SAND
    return EarthClass.DUST
