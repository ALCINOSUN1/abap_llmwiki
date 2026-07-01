"""Validate a wiki page's frontmatter against its type schema.

Checks:
1. `type` field present and value is a known page type.
2. All required fields for that type are present.
3. Field values are the correct Python type.
4. Constrained-enum fields have allowed values.

Returns a list of error strings (empty if valid).
"""
from pathlib import Path
from typing import List
from validators.page_loader import load_page, PageParseError
from validators.schemas import SCHEMA_BY_TYPE, ENUM_VALUES


class FrontmatterError(Exception):
    pass


def _check_enum(fm: dict, field: str, allowed: set, errors: List[str]) -> None:
    if field in fm and fm[field] not in allowed:
        errors.append(
            f"field '{field}' has invalid value '{fm[field]}' "
            f"(allowed: {sorted(allowed)})"
        )


def validate_frontmatter(path: Path) -> List[str]:
    errors: List[str] = []
    try:
        fm, _ = load_page(path)
    except PageParseError as e:
        return [str(e)]

    page_type = fm.get("type")
    if page_type is None:
        return ["missing required field 'type'"]

    schema = SCHEMA_BY_TYPE.get(page_type)
    if schema is None:
        return [f"unknown_type '{page_type}' (allowed: {sorted(SCHEMA_BY_TYPE.keys())})"]

    for field, expected_type in schema:
        if field not in fm:
            errors.append(f"missing required field '{field}'")
            continue
        value = fm[field]
        # None is not a valid value for a required field (unless field is nullable — not modelled here)
        if value is None:
            errors.append(f"field '{field}' is null but required")
            continue
        if not isinstance(value, expected_type):
            errors.append(
                f"field '{field}' has wrong type "
                f"(got {type(value).__name__}, expected {expected_type})"
            )

    # Enum checks
    if page_type == "pitfall":
        _check_enum(fm, "severity", ENUM_VALUES["pitfall_severity"], errors)
    else:
        _check_enum(fm, "severity", ENUM_VALUES["severity"], errors)
    _check_enum(fm, "style", ENUM_VALUES["style"], errors)
    _check_enum(fm, "confidence", ENUM_VALUES["confidence"], errors)
    _check_enum(fm, "filed_from", ENUM_VALUES["filed_from"], errors)
    _check_enum(fm, "lang", ENUM_VALUES["lang"], errors)
    if page_type == "api":
        _check_enum(fm, "kind", ENUM_VALUES["kind"], errors)

    return errors
