from jsonsmith.validator import validate_data


def test_valid_payload_passes() -> None:
    schema = {
        "type": "object",
        "required": ["name", "port"],
        "additionalProperties": False,
        "properties": {
            "name": {"type": "string", "minLength": 2},
            "port": {"type": "integer", "minimum": 1, "maximum": 65535},
        },
    }
    errors = validate_data({"name": "api", "port": 8080}, schema)
    assert errors == []


def test_reports_missing_required_type_and_additional_properties() -> None:
    schema = {
        "type": "object",
        "required": ["name", "port"],
        "additionalProperties": False,
        "properties": {
            "name": {"type": "string"},
            "port": {"type": "integer", "minimum": 1},
        },
    }
    errors = validate_data({"port": 0, "extra": True}, schema)
    paths = {e.path for e in errors}
    assert "$.name" in paths
    assert "$.port" in paths
    assert "$.extra" in paths
