"""TsuchAI — Earth-element LLM oracle for Solana meme coin ground truth analysis."""

__version__ = "0.2.1"
__author__ = "tsuchain"

from tsuchai.engine import TsuchEngine
from tsuchai.models import (
    EarthClass,
    GroundReport,
    TokenSnapshot,
    classify_earth,
)

__all__ = [
    "TsuchEngine",
    "TokenSnapshot",
    "GroundReport",
    "EarthClass",
    "classify_earth",
]
