# Changelog

All notable changes to TsuchAI are documented here.

## [0.2.1] - 2026-04-15
### Fixed
- Handle empty narrative edge case in coherence analyzer
- Improve root depth calculation for tokens with zero initial holders

## [0.2.0] - 2026-04-08
### Added
- Earth classification: BEDROCK → GRANITE → CLAY → SAND → DUST
- `rank` CLI command for batch token comparison
- Docker and docker-compose support
- Integration tests for full engine pipeline

### Changed
- Rebalanced ground score weights (root_depth 30%, coherence 25%, momentum 25%, soil 20%)
- CLI output now uses Rich panels with color-coded earth classes

## [0.1.1] - 2026-03-22
### Added
- CLI entry point (`tsuchai analyze`, `tsuchai rank`)
- NarrativeAgent LLM integration with heuristic fallback
- SignalAgent for one-line insights

### Fixed
- Momentum spike detection false positives on zero-price snapshots

## [0.1.0] - 2026-02-28
### Added
- Initial release
- Core analysis engine: root depth, coherence, momentum, community soil
- 40+ unit tests across all analyzers
- CI/CD matrix for Python 3.10/3.11/3.12
