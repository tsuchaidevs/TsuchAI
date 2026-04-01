# Contributing to TsuchAI

We welcome contributions that deepen the earth analysis. Here's how to get started.

## Development Setup

```bash
git clone https://github.com/tsuchain/tsuchai.git
cd tsuchai
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest tests/ -v
pytest tests/ --cov=tsuchai --cov-report=term-missing
```

## Code Style

We use `ruff` for linting:

```bash
ruff check tsuchai/ cli/ tests/
```

## Submitting a PR

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Write tests for new functionality
4. Ensure all tests pass
5. Open a PR against `main`

## Contributors

Thanks to everyone who has helped TsuchAI read the earth more clearly:

- **tsuchain** — project founder
- **kael-dev** — analyzer architecture
- **mina-0x** — agent integration
- **r3ix** — CLI and Docker

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
