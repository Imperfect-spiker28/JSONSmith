"""Lightweight JSON Schema validator with path-level error reporting."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ValidationErrorItem:
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {"path": self.path, "message": self.message}


def _matches_type(value: Any, expected: str) -> bool:
    if expected == "null":
        return value is None
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return (isinstance(value, (int, float))) and not isinstance(value, bool)
    if expected == "string":
        return isinstance(value, str)
    if expected == "array":
        return isinstance(value, list)
    if expected == "object":
        return isinstance(value, dict)
    return True


def validate_data(data: Any, schema: dict[str, Any], path: str = "$") -> list[ValidationErrorItem]:
    """Validate data recursively against a JSON Schema subset."""
    errors: list[ValidationErrorItem] = []

    expected_type = schema.get("type")
    if expected_type is not None:
        allowed = expected_type if isinstance(expected_type, list) else [expected_type]
        if not any(_matches_type(data, t) for t in allowed):
            errors.append(
                ValidationErrorItem(
                    path=path,
                    message=f"Expected type {expected_type!r}, got {type(data).__name__}",
                )
            )
            return errors

    if "enum" in schema and data not in schema["enum"]:
        errors.append(
            ValidationErrorItem(path=path, message=f"Value {data!r} is not in enum {schema['enum']!r}")
        )

    if isinstance(data, str):
        if "minLength" in schema and len(data) < schema["minLength"]:
            errors.append(
                ValidationErrorItem(path=path, message=f"String length {len(data)} < minLength {schema['minLength']}")
            )
        if "maxLength" in schema and len(data) > schema["maxLength"]:
            errors.append(
                ValidationErrorItem(path=path, message=f"String length {len(data)} > maxLength {schema['maxLength']}")
            )

    if isinstance(data, (int, float)) and not isinstance(data, bool):
        if "minimum" in schema and data < schema["minimum"]:
            errors.append(ValidationErrorItem(path=path, message=f"Value {data} < minimum {schema['minimum']}"))
        if "maximum" in schema and data > schema["maximum"]:
            errors.append(ValidationErrorItem(path=path, message=f"Value {data} > maximum {schema['maximum']}"))

    if isinstance(data, list) and "items" in schema and isinstance(schema["items"], dict):
        for idx, item in enumerate(data):
            errors.extend(validate_data(item, schema["items"], f"{path}[{idx}]"))

    if isinstance(data, dict):
        props = schema.get("properties", {})
        for req_key in schema.get("required", []):
            if req_key not in data:
                errors.append(ValidationErrorItem(path=f"{path}.{req_key}", message="Missing required property"))

        additional_allowed = schema.get("additionalProperties", True)
        for key, val in data.items():
            if key in props:
                errors.extend(validate_data(val, props[key], f"{path}.{key}"))
            elif additional_allowed is False:
                errors.append(ValidationErrorItem(path=f"{path}.{key}", message="Additional property not allowed"))

    return errors
