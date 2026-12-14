# JSONSmith Architecture

## Source Modules

- `src/jsonsmith/__init__.py`
- `src/jsonsmith/cli.py`
- `src/jsonsmith/infer.py`
- `src/jsonsmith/validator.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
