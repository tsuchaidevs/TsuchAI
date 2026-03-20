# API Reference

## TsuchEngine

The main analysis engine.

### Constructor

```python
from tsuchai import TsuchEngine

engine = TsuchEngine(api_key=None)
```

- `api_key` (optional): Anthropic API key. Falls back to `ANTHROPIC_API_KEY` env var. Without it, heuristic mode is used.

### Methods

#### `analyze(token_ca, snapshots) -> GroundReport`

Analyze a single token.

```python
from tsuchai import TsuchEngine, TokenSnapshot

engine = TsuchEngine()
snapshots = [
    TokenSnapshot(
        token_ca="So111...",
        timestamp=1704067200.0,
        market_cap=500_000,
        holder_count=1200,
        volume_24h=75_000,
        price_usd=0.00042,
        age_days=45,
        narratives=["LP locked. Audited. Community driven."],
    )
]
report = engine.analyze("So111...", snapshots)
print(report.earth_class.value)   # "GRANITE"
print(report.ground_score)        # 74.3
```

#### `batch_analyze(tokens) -> dict[str, GroundReport]`

Analyze multiple tokens at once.

```python
tokens = {
    "tokenA": snapshots_a,
    "tokenB": snapshots_b,
}
results = engine.batch_analyze(tokens)
```

#### `rank(tokens) -> list[tuple[str, GroundReport]]`

Rank tokens by ground score, highest first.

```python
ranked = engine.rank(tokens)
for ca, report in ranked:
    print(f"{ca}: {report.ground_score:.1f} ({report.earth_class.value})")
```

## TokenSnapshot

```python
TokenSnapshot(
    token_ca: str,        # Solana contract address
    timestamp: float,     # Unix timestamp
    market_cap: float,    # Market cap in USD
    holder_count: int,    # Number of unique holders
    volume_24h: float,    # 24h trading volume in USD
    price_usd: float,     # Token price in USD
    age_days: float = 0,  # Days since token creation
    narratives: list[str] = [],  # Text descriptions / tweets / TG posts
)
```

## GroundReport

```python
report.token_ca          # str
report.ground_score      # float (0-100)
report.earth_class       # EarthClass enum
report.is_buildable      # bool (BEDROCK or GRANITE)
report.llm_insight       # str (one-line AI insight)
report.to_dict()         # dict representation
```

## EarthClass

```python
from tsuchai.models import EarthClass
EarthClass.BEDROCK  # 85-100
EarthClass.GRANITE  # 70-84
EarthClass.CLAY     # 50-69
EarthClass.SAND     # 30-49
EarthClass.DUST     # 0-29
```
