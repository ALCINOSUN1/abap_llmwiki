"""Minimal required-field schemas per page type.

Each entry lists (field_name, expected_python_type_or_tuple).
list means "list of anything"; dict means "mapping".
None means "must be present, can be any/null value".
"""
import datetime
from typing import Any, Dict, List, Tuple

FieldSpec = Tuple[str, Any]  # (name, type)

RULE_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("id", str),
    ("severity", str),
    ("title", str),
    ("applies_to", list),
    ("release_min", (int, float, str)),
    ("style", str),
    ("sources", str),
    ("detection", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

SNIPPET_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("id", str),
    ("title", str),
    ("release_min", (int, float, str)),
    ("style", str),
    ("depends_on", str),
    ("enforces_rules", str),
    ("inputs", list),
    ("outputs", list),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

API_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("kind", str),
    ("name", str),
    ("release_min", (int, float, str)),
    ("transactional", bool),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

LANGUAGE_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("aliases", list),
    ("category", str),
    ("release_min", (int, float, str)),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

PATTERN_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("problem", str),
    ("applies_to", list),
    ("release_min", (int, float, str)),
    ("uses_api", str),
    ("enforces_rules", str),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

PITFALL_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("id", str),
    ("title", str),
    ("signals", list),
    ("severity", str),
    ("root_cause_summary", str),
    ("sources", str),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
    ("confidence", str),
]

SOURCE_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("slug", str),
    ("source_file", str),
    ("source_hash", str),
    ("lang", str),
    ("date_ingested", (str, datetime.date)),
    ("key_claims", list),
    ("extracted_identifiers_count", int),
    ("pages_derived", str),
    ("confidence", str),
]

SYNTHESIS_REQUIRED: List[FieldSpec] = [
    ("type", str),
    ("title", str),
    ("question", str),
    ("sources", str),
    ("filed_from", str),
    ("date", (str, datetime.date)),
    ("extension_points", list),
    ("consumer_constraints_expected", list),
]

SCHEMA_BY_TYPE: Dict[str, List[FieldSpec]] = {
    "rule": RULE_REQUIRED,
    "snippet": SNIPPET_REQUIRED,
    "api": API_REQUIRED,
    "language": LANGUAGE_REQUIRED,
    "pattern": PATTERN_REQUIRED,
    "pitfall": PITFALL_REQUIRED,
    "source": SOURCE_REQUIRED,
    "synthesis": SYNTHESIS_REQUIRED,
}

# Enum values for constrained fields
ENUM_VALUES: Dict[str, set] = {
    "severity": {"MUST", "SHOULD", "MUST_NOT"},
    "style": {"any", "modern", "classic"},
    "confidence": {"high", "medium", "low"},
    "filed_from": {"query", "task"},
    "lang": {"en", "zh", "mixed"},
    "kind": {
        "function_module", "bapi", "class", "method",
        "badi", "cds_view", "table", "structure",
    },
    "pitfall_severity": {"high", "medium", "low"},
}
