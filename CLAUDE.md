# TsuchAI — Project Context

## What is this

Earth-element LLM oracle for Solana meme coin ground truth analysis.

Measures the quality of a token's foundation across 4 metrics:
- **Root Depth** — holder retention + age
- **Narrative Coherence** — authentic vs pump language
- **Momentum** — spike-free volume consistency
- **Community Soil** — organic growth rate

Outputs a Ground Score (0-100) and Earth Classification (BEDROCK → DUST).

## Stack

- **Python 3.10+** — core engine + analyzers
- **CLI** — typer + rich
- **LLM** — Claude Haiku via Anthropic SDK (optional, heuristic fallback always available)
- **Docker** — containerized deployment

## Tests

```bash
pytest tests/ -v
pytest tests/ --cov=tsuchai --cov-report=term-missing
```

## GitHub Account

- Owner: `tsuchain`
- Dedicated account for this project only

## Commit Style

```
feat(module): description
Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```
