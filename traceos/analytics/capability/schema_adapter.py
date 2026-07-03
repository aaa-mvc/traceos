"""
Schema Adapter: Capability Schema Spec → TraceOS CapabilityDimension.

  Spec repo: https://github.com/aaa-mvc/capability-schema-spec
  Runtime:   https://github.com/aaa-mvc/traceos

This module is a validation and transformation layer only.
It does NOT participate in runtime execution.
It does NOT modify any existing analyzer.
It does NOT import from capability-schema-spec.

Direction: spec → runtime (one-way only).

Purpose:
  Prove that a Capability Schema YAML (per capability-schema-spec)
  can be consumed by TraceOS without modifying the runtime.

Usage (validation only, not in execution path):
  from traceos.analytics.capability.schema_adapter import load_schema
  dims = load_schema("path/to/schema.yaml")
  # dims is a frozen list of CapabilityDimension objects.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from traceos.core.domain import CapabilityDimension

# ── Required Schema Structure ────────────────────────────
# A valid Capability Schema YAML must have these top-level keys.

REQUIRED_TOP_KEYS = {"domain", "capabilities"}
REQUIRED_CAP_KEYS = {"id", "label", "metrics"}
REQUIRED_METRIC_KEYS = {"id", "name", "unit"}


class SchemaValidationError(ValueError):
    """Raised when a schema YAML does not conform to Capability Schema Spec."""


def load_schema(path: str | Path) -> tuple[CapabilityDimension, ...]:
    """Load a Capability Schema YAML and convert to immutable CapabilityDimension objects.

    This is a PURE TRANSFORMATION function:
      - Reads YAML
      - Validates structure per capability-schema-spec
      - Maps to TraceOS internal type
      - Returns frozen, immutable result

    It does NOT:
      - Interpret capability semantics
      - Optimize or rewrite metric definitions
      - Participate in runtime execution
      - Import from capability-schema-spec

    Args:
        path: Path to a Capability Schema YAML file.

    Returns:
        Tuple of frozen CapabilityDimension objects (immutable).

    Raises:
        SchemaValidationError: If the YAML structure is invalid.
        FileNotFoundError: If the path does not exist.
    """
    path = Path(path).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Schema file not found: {path}")

    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SchemaValidationError("Schema must be a YAML mapping")

    _validate_structure(raw)
    return _to_dimensions(raw)


def validate_schema(path: str | Path) -> list[str]:
    """Validate a schema file without loading dimensions.

    Returns a list of errors. Empty list = valid.
    """
    try:
        load_schema(path)
        return []
    except SchemaValidationError as e:
        return [str(e)]


# ── Internal: validation ─────────────────────────────────

def _validate_structure(raw: dict) -> None:
    """Validate top-level and per-entry structure against Capability Schema Spec."""
    missing = REQUIRED_TOP_KEYS - set(raw.keys())
    if missing:
        raise SchemaValidationError(
            f"Missing required top-level keys: {missing}")

    if not isinstance(raw["capabilities"], list):
        raise SchemaValidationError("'capabilities' must be a list")

    for i, cap in enumerate(raw["capabilities"]):
        _validate_capability(cap, i)


def _validate_capability(cap: dict, index: int) -> None:
    if not isinstance(cap, dict):
        raise SchemaValidationError(
            f"capabilities[{index}] must be a mapping")
    missing = REQUIRED_CAP_KEYS - set(cap.keys())
    if missing:
        raise SchemaValidationError(
            f"capabilities[{index}] missing keys: {missing}")
    metrics = cap.get("metrics", [])
    if not isinstance(metrics, list):
        raise SchemaValidationError(
            f"capabilities[{index}].metrics must be a list")
    for j, m in enumerate(metrics):
        if not isinstance(m, dict):
            raise SchemaValidationError(
                f"capabilities[{index}].metrics[{j}] must be a mapping")
        missing_m = REQUIRED_METRIC_KEYS - set(m.keys())
        if missing_m:
            raise SchemaValidationError(
                f"capabilities[{index}].metrics[{j}] missing keys: {missing_m}")


# ── Internal: transformation ─────────────────────────────

def _to_dimensions(raw: dict) -> tuple[CapabilityDimension, ...]:
    """Transform schema entries to frozen CapabilityDimension objects.

    Structural mapping only:
      schema capability.id   → CapabilityDimension.id
      schema capability.label → CapabilityDimension.label
      schema capability.metrics[*].id → CapabilityDimension.metrics

    No semantic interpretation. No metric value computation.
    """
    dims = []
    for cap in raw["capabilities"]:
        metric_ids = [m["id"] for m in cap.get("metrics", [])]
        # Distribute weight equally if not specified
        weight = cap.get("weight", 1.0 / max(len(raw["capabilities"]), 1))
        dims.append(CapabilityDimension(
            id=cap["id"],
            name=cap.get("name", cap["id"]),
            label=cap["label"],
            description=cap.get("description", ""),
            weight=weight,
            metrics=metric_ids,
        ))
    return tuple(dims)
