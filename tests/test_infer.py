from jsonsmith.infer import SCHEMA_URI, infer_schema


def test_infers_object_with_formats() -> None:
    payload = {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "anwin@example.com",
        "website": "https://www.anwincm.dev",
        "created_at": "2026-11-25T23:50:00Z",
        "age": 20,
        "active": True,
    }
    schema = infer_schema(payload, title="User")
    assert schema["$schema"] == SCHEMA_URI
    assert schema["title"] == "User"
    assert schema["properties"]["id"]["format"] == "uuid"
    assert schema["properties"]["email"]["format"] == "email"
    assert schema["properties"]["website"]["format"] == "uri"
    assert schema["properties"]["created_at"]["format"] == "date-time"
    assert schema["properties"]["age"]["type"] == "integer"
    assert schema["properties"]["active"]["type"] == "boolean"
    assert set(schema["required"]) == set(payload.keys())


def test_merges_array_of_heterogeneous_objects() -> None:
    payload = [
        {"id": 1, "name": "Node A"},
        {"id": 2, "name": "Node B", "notes": "optional"},
    ]
    schema = infer_schema(payload)
    assert schema["type"] == "array"
    item_schema = schema["items"]
    assert set(item_schema["required"]) == {"id", "name"}
    assert "notes" in item_schema["properties"]
