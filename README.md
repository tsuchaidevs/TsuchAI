<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=2,6,14,22,30&height=200&section=header&text=TsuchAI&fontSize=72&fontColor=fff&animation=fadeIn&fontAlignY=38&desc=Read%20the%20earth.%20Find%20the%20roots.&descAlignY=60&descAlign=50" width="100%" />

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![CI](https://img.shields.io/github/actions/workflow/status/tsuchain/tsuchai/ci.yml?style=flat-square&label=CI)](https://github.com/tsuchain/tsuchai/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![PyPI](https://img.shields.io/pypi/v/tsuchai?style=flat-square)](https://pypi.org/project/tsuchai/)

</div>

---

Most Solana meme coins are built on sand. TsuchAI reads the earth beneath them.

While others chase price action, TsuchAI measures what price cannot hide — the quality of a token's foundation: how deep its roots go, how authentic its narrative is, whether its community is growing organically, and whether its price history shows real adoption or an orchestrated pump.

Built with Claude Haiku for narrative analysis and a deterministic heuristic engine that runs without any API key.

---

## How It Works

```
Snapshots (on-chain data over time)
         │
         ▼
   ┌─────────────────────────────────┐
   │         TsuchEngine             │
   │                                 │
   │  ┌──────────┐  ┌─────────────┐ │
   │  │Root Depth│  │  Coherence  │ │
   │  │ (30%)    │  │   (25%)     │ │
   │  └──────────┘  └─────────────┘ │
   │  ┌──────────┐  ┌─────────────┐ │
   │  │Momentum  │  │  Community  │ │
   │  │  (25%)   │  │  Soil (20%) │ │
   │  └──────────┘  └─────────────┘ │
   │              │                 │
   │        Ground Score            │
   │         (0 – 100)              │
   └────────────┬────────────────── ┘
                │
                ▼
        Earth Classification
   🪨 BEDROCK  →  85–100  →  Unshakeable
   🏔 GRANITE  →  70–84   →  Solid and stable
   🌍 CLAY     →  50–69   →  Workable but soft
   🏜 SAND     →  30–49   →  Shifting ground
   💨 DUST     →  0–29    →  Blowing in the wind
```

---

## Metrics

### Root Depth

Measures how deeply rooted the token's community is. Holder retention over time, token age (capped at 180 days), and stability of the holder base. A token that launched last week and dumped half its holders is DUST regardless of its narrative.

### Narrative Coherence

Pattern-detection across social text: authentic signals (LP locked, audited, doxxed, DAO governance, roadmap, burned tokens, open source) versus pump signals (100x, moon, ape now, FOMO, guaranteed safe, hidden gem). When `ANTHROPIC_API_KEY` is available, Claude Haiku blends in semantic understanding for a more nuanced read.

### Momentum

Detects pump-dump attack patterns in price history. Any move up >40% followed by a drop >25% in consecutive windows counts as a spike. Consistent volume without spikes scores high. Wash trading patterns show up as low volume consistency.

### Community Soil

Organic holder growth between 0.3–8% per day is the signal. Below that: the community is dying. Above that: likely bot farming or coordinated shill campaigns. The sweet spot of steady, sustainable growth is what BEDROCK tokens share.

---

## Install

```bash
pip install tsuchai
```

Or from source:

```bash
git clone https://github.com/tsuchain/tsuchai.git
cd tsuchai
pip install -e ".[dev]"
```

---

## Usage

### CLI

```bash
# Analyze a token (demo mode — no API key needed)
tsuchai analyze So11111111111111111111111111111111111111112 --demo

# With LLM narrative analysis
ANTHROPIC_API_KEY=your_key tsuchai analyze <token_ca>

# Rank multiple tokens
tsuchai rank CA_1 CA_2 CA_3 CA_4 --top 3
```

**Example output:**
```
╭─ TsuchAI — So111111111111... ─────────────────╮
│  🏔 GRANITE                                    │
│  Ground Score: 74.3 / 100                      │
│  GRANITE: organic growth detected,             │
│           foundation appears stable.           │
╰────────────────────────────────────────────────╯

 Metric            Score  Detail
 ─────────────────────────────────────────────────
 Root Depth         68.2  age_bonus=0.42 retention=0.85
 Coherence          81.4  Narrative appears authentic
 Momentum           72.1  spikes=0 consistency=0.88
 Community Soil     75.9  growth=1.84%/day organic=True
```

### Python API

```python
from tsuchai import TsuchEngine, TokenSnapshot

engine = TsuchEngine()  # set ANTHROPIC_API_KEY for LLM mode

snapshots = [
    TokenSnapshot(
        token_ca="YourTokenCA",
        timestamp=1704067200.0 + i * 86400,
        market_cap=500_000 + i * 10_000,
        holder_count=1000 + i * 25,
        volume_24h=75_000,
        price_usd=0.00042 + i * 0.000005,
        age_days=45 + i,
        narratives=["LP locked. Audited. DAO governance active."],
    )
    for i in range(10)
]

report = engine.analyze("YourTokenCA", snapshots)

print(report.earth_class.value)  # "GRANITE"
print(report.ground_score)       # 74.3
print(report.is_buildable)       # True
print(report.llm_insight)        # "GRANITE: organic growth detected..."
print(report.to_dict())          # full JSON-serializable report
```

### Batch Analysis

```python
tokens = {
    "tokenA": snapshots_a,
    "tokenB": snapshots_b,
    "tokenC": snapshots_c,
}

ranked = engine.rank(tokens)
for ca, report in ranked:
    print(f"{ca[:12]} | {report.earth_class.value:8} | {report.ground_score:.1f}")
```

---

## Docker

```bash
# Build and run
docker compose up

# Analyze a specific token
docker run --rm -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY tsuchai \
  analyze <token_ca> --demo
```

---

## Development

```bash
pytest tests/ -v
pytest tests/ --cov=tsuchai --cov-report=term-missing
ruff check tsuchai/ cli/ tests/
```

Current test coverage: **70%+** across all analyzers, engine, and utilities.

---

## Earth vs Other Metrics

| Metric | Market Cap | Holder Count | TsuchAI Ground Score |
|--------|-----------|--------------|----------------------|
| Gameable? | Yes | Yes (bots) | Harder |
| Measures narrative quality | No | No | Yes |
| Detects pump-dump patterns | No | No | Yes |
| Organic growth signal | No | Partial | Yes |
| Works without API key | — | — | Yes |

---

## Configuration

```env
# .env
ANTHROPIC_API_KEY=your_key   # optional — enables LLM narrative analysis
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
LOG_LEVEL=INFO
CACHE_TTL=300
CACHE_MAX_SIZE=1000
```

---

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=30,22,14,6,2&height=120&section=footer" width="100%" />
