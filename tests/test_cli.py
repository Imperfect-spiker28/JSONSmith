import json
from pathlib import Path

from jsonsmith.cli import main


def test_cli_infer_and_validate_roundtrip(tmp_path: Path, capsys) -> None:
    data_path = tmp_path / "payload.json"
    schema_path = tmp_path / "schema.json"
    data_path.write_text(json.dumps({"service": "envdoctor", "count": 3}), encoding="utf-8")

    assert main(["infer", str(data_path), "-o", str(schema_path)]) == 0
    assert schema_path.exists()
    capsys.readouterr()

    assert main(["validate", str(data_path), "--schema", str(schema_path), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["valid"] is True
    assert report["errors"] == []


def test_cli_validate_failure_exit_code(tmp_path: Path) -> None:
    data_path = tmp_path / "bad.json"
    schema_path = tmp_path / "schema.json"
    data_path.write_text(json.dumps({"count": "not-an-int"}), encoding="utf-8")
    schema_path.write_text(json.dumps({"type": "object", "properties": {"count": {"type": "integer"}}}), encoding="utf-8")

    assert main(["validate", str(data_path), "--schema", str(schema_path)]) == 1
