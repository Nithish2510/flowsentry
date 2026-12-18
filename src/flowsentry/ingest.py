"""CSV parsing and explicit input-quality accounting."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path

from .model import Reading


def _parse_timestamp(value: str) -> datetime:
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    result = datetime.fromisoformat(normalized)
    if result.tzinfo is None:
        result = result.replace(tzinfo=timezone.utc)
    return result.astimezone(timezone.utc)


def load_readings(
    path: Path,
    site_col: str = "site_id",
    timestamp_col: str = "timestamp",
    volume_col: str = "liters",
) -> tuple[list[Reading], dict[str, int]]:
    """Load valid rows and return a categorized audit alongside them."""
    audit = {
        "source_rows": 0,
        "accepted_rows": 0,
        "invalid_timestamp": 0,
        "invalid_site": 0,
        "invalid_volume": 0,
        "negative_volume": 0,
        "duplicate_site_timestamp": 0,
    }
    readings: list[Reading] = []
    seen: set[tuple[str, datetime]] = set()
    with path.open("r", newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        headers = set(reader.fieldnames or [])
        required = {site_col, timestamp_col, volume_col}
        missing = required - headers
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
        for row in reader:
            audit["source_rows"] += 1
            site = (row.get(site_col) or "").strip()
            if not site:
                audit["invalid_site"] += 1
                continue
            try:
                timestamp = _parse_timestamp(row.get(timestamp_col) or "")
            except (ValueError, OverflowError):
                audit["invalid_timestamp"] += 1
                continue
            try:
                liters = float((row.get(volume_col) or "").strip())
            except (ValueError, AttributeError):
                audit["invalid_volume"] += 1
                continue
            if not isfinite(liters):
                audit["invalid_volume"] += 1
                continue
            if liters < 0:
                audit["negative_volume"] += 1
                continue
            key = (site, timestamp)
            if key in seen:
                audit["duplicate_site_timestamp"] += 1
                continue
            seen.add(key)
            readings.append(Reading(site, timestamp, liters))
            audit["accepted_rows"] += 1
    if not readings:
        raise ValueError("No valid meter readings were found in the input file.")
    readings.sort(key=lambda item: (item.site_id, item.timestamp))
    return readings, audit
