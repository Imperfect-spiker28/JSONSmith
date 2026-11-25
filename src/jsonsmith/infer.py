"""JSON Schema (Draft 2020-12) inference from JSON values."""

import re
from typing import Any

SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"

_UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_DATETIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
_URI_RE = re.compile(r"^https?://[^\s]+$")


def _infer_string_format(value: str) -> str | None:
    if _UUID_RE.match(value):
        return "uuid"
    if _EMAIL_RE.match(value):
        return "email"
    if _DATETIME_RE.match(value):
        return "date-time"
    if _URI_RE.match(value):
        return "uri"
    return None


def _merge_schemas(schemas: list[dict[str, Any]]) -> dict[str, Any]:
    if not schemas:
        return {}
    if len(schemas) == 1:
        return schemas[0]

    types: list[str] = []
    for s in schemas:
        t = s.get("type")
        if isinstance(t, list):
            for item in t:
                if item not in types:
                    types.append(item)
        elif isinstance(t, str) and t not in types:
            types.append(t)

    if types == ["object"]:
        all_props: dict[str, list[dict[str, Any]]] = {}
        key_counts: dict[str, int] = {}
        for s in schemas:
            props = s.get("properties", {})
            for k, v in props.items():
                all_props.setdefault(k, []).append(v)
                key_counts[k] = key_counts.get(k, 0) + 1
        merged_props = {k: _merge_schemas(v_list) for k, v_list in all_props.items()}
        required = [k for k, cnt in key_counts.items() if cnt == len(schemas)]
        out: dict[str, Any] = {"type": "object", "properties": merged_props}
        if required:
            out["required"] = required
        return out

    if set(types) == {"integer", "number"}:
        return {"type": "number"}

    if len(types) == 1:
        return {"type": types[0]}
    if types:
        return {"type": types}
    return {}


def infer_node(value: Any) -> dict[str, Any]:
    """Infer a JSON Schema fragment for a single Python/JSON value."""
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "boolean"}
    if isinstance(value, int):
        return {"type": "integer"}
    if isinstance(value, float):
        return {"type": "number"}
    if isinstance(value, str):
        schema: dict[str, Any] = {"type": "string"}
        fmt = _infer_string_format(value)
        if fmt:
            schema["format"] = fmt
        return schema
    if isinstance(value, list):
        if not value:
            return {"type": "array"}
        item_schemas = [infer_node(item) for item in value]
        return {"type": "array", "items": _merge_schemas(item_schemas)}
    if isinstance(value, dict):
        props = {k: infer_node(v) for k, v in value.items()}
        out: dict[str, Any] = {"type": "object", "properties": props}
        if props:
            out["required"] = list(props.keys())
        return out
    return {}


def infer_schema(data: Any, title: str | None = None) -> dict[str, Any]:
    """Generate a top-level Draft 2020-12 JSON Schema from parsed JSON data."""
    body = infer_node(data)
    schema: dict[str, Any] = {"$schema": SCHEMA_URI}
    if title:
        schema["title"] = title
    schema.update(body)
    return schema
