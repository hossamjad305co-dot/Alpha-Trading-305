# Contributing to Alpha Trading 305

We welcome contributions from quantitative analysts, software engineers, and machine learning researchers.

## Development Workflow
1. Fork and create a feature branch off `develop`.
2. Follow the Python code standards:
   - Type hints on all functions and classes
   - Pydantic v2 schemas for input/output boundaries
   - Black formatting and Flake8 / Ruff linting
   - Deterministic test coverage with `pytest`
3. Verify that all risk engine tests pass without warnings.
4. Ensure no hardcoded credentials or API tokens exist.
5. Submit a pull request targeting `develop`.

## Testing Policy
Every new agent, broker adapter, or quantitative indicator must include:
- Unit tests with mock fixtures
- Edge case tests (e.g. division by zero in indicators, missing OHLCV bars, extreme volatility spikes)
- Risk engine rejection tests
