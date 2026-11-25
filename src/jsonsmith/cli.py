"""Command-line interface for JSONSmith."""

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .infer import infer_schema
from .validator import validate_data


def _load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jsonsmith",
        description="Infer Draft 2020-12 JSON Schemas and validate JSON payloads.",
    )
    parser.add_argument("--version", action="version", version=f"jsonsmith {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    infer_cmd = sub.add_parser("infer", help="Infer JSON Schema from a sample JSON file")
    infer_cmd.add_argument("input", type=Path, help="Input JSON file")
    infer_cmd.add_argument("--title", default=None, help="Optional schema title")
    infer_cmd.add_argument("-o", "--output", type=Path, default=None, help="Write schema to file")

    val_cmd = sub.add_parser("validate", help="Validate a JSON file against a JSON Schema")
    val_cmd.add_argument("input", type=Path, help="JSON payload file")
    val_cmd.add_argument("--schema", type=Path, required=True, help="JSON Schema file")
    val_cmd.add_argument("--json", action="store_true", help="Emit JSON report")

    fmt_cmd = sub.add_parser("format", help="Format or minify a JSON file")
    fmt_cmd.add_argument("input", type=Path, help="Input JSON file")
    fmt_cmd.add_argument("--minify", action="store_true", help="Minify output")
    fmt_cmd.add_argument("--sort-keys", action="store_true", help="Sort object keys")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        data = _load_json(args.input)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error reading {args.input}: {exc}", file=sys.stderr)
        return 1

    if args.command == "infer":
        schema = infer_schema(data, title=args.title)
        rendered = json.dumps(schema, indent=2)
        if args.output:
            args.output.write_text(rendered + "\n", encoding="utf-8")
            print(f"Wrote schema to {args.output}")
        else:
            print(rendered)
        return 0

    if args.command == "validate":
        try:
            schema = _load_json(args.schema)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Error reading schema {args.schema}: {exc}", file=sys.stderr)
            return 1
        errors = validate_data(data, schema)
        if args.json:
            print(json.dumps({"valid": not errors, "errors": [e.to_dict() for e in errors]}, indent=2))
        else:
            if not errors:
                print(f"[OK] {args.input} matches {args.schema}")
            else:
                print(f"[FAIL] {len(errors)} validation error(s):")
                for err in errors:
                    print(f"  - {err.path}: {err.message}")
        return 0 if not errors else 1

    if args.command == "format":
        if args.minify:
            print(json.dumps(data, separators=(",", ":"), sort_keys=args.sort_keys))
        else:
            print(json.dumps(data, indent=2, sort_keys=args.sort_keys))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
