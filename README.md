# JSONSmith

Zero-dependency Python CLI to infer Draft 2020-12 JSON Schemas from sample payloads and validate JSON documents in CI.

## Features
- **Schema Inference (`infer`):** Generates Draft 2020-12 schemas from single objects or arrays of samples, merging optional vs. required keys and detecting `uuid`, `email`, `uri`, and `date-time` string formats.
- **Validation (`validate`):** Recursive path-level validation (`type`, `required`, `enum`, `minimum`/`maximum`, `minLength`/`maxLength`, `additionalProperties`) with `--json` CI reporting.
- **Formatting (`format`):** Pretty-print, minify (`--minify`), or sort keys (`--sort-keys`).

## Installation

```bash
pip install -e .
```

## Usage

```bash
jsonsmith infer examples/sample.json --title SampleEvent -o examples/sample.schema.json
jsonsmith validate examples/sample.json --schema examples/sample.schema.json --json
jsonsmith format examples/sample.json --sort-keys
```

## Tests

```bash
pip install -e ".[dev]"
pytest -v
```
