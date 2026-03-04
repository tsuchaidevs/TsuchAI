import time
import pytest
from tsuchai.models import TokenSnapshot


BASE_TS = 1704067200.0  # 2024-01-01 00:00:00 UTC
DAY = 86400.0


def make_snapshot(
    ca="testCA123",
    days_offset=0,
    market_cap=500_000.0,
    holders=1000,
    volume=50_000.0,
    price=0.001,
    age_days=30.0,
    narratives=None,
) -> TokenSnapshot:
    return TokenSnapshot(
        token_ca=ca,
        timestamp=BASE_TS + days_offset * DAY,
        market_cap=market_cap,
        holder_count=holders,
        volume_24h=volume,
        price_usd=price,
        age_days=age_days,
        narratives=narratives or [],
    )


@pytest.fixture
def steady_snapshots():
    return [
        make_snapshot(days_offset=i, holders=1000 + i * 10, volume=50_000, price=0.001 + i * 0.00001, age_days=30 + i)
        for i in range(10)
    ]


@pytest.fixture
def pump_dump_snapshots():
    prices = [0.001, 0.001, 0.005, 0.001, 0.0008, 0.008, 0.002]
    return [
        make_snapshot(days_offset=i, price=prices[i], volume=100_000)
        for i in range(7)
    ]


@pytest.fixture
def authentic_narratives():
    return [
        "LP locked for 1 year. Contract audited by certik. Team is doxxed.",
        "Roadmap includes NFT marketplace and DAO governance. Community driven.",
        "Tokenomics: 50% burned, 30% LP, 20% team locked 2 years.",
    ]


@pytest.fixture
def pump_narratives():
    return [
        "🚀🚀🚀 100x gem!! Ape in NOW don't miss this moonshot!!",
        "Next SHIB!! Last chance to buy before it moons!! FOMO!!",
        "Hidden gem 1000x guaranteed safe no rug!! 💎💎💎",
    ]
