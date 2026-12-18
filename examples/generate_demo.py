#!/usr/bin/env python3
"""Create deterministic hourly interval-volume data for FlowSentry."""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


def generate(output: Path, days: int = 70, seed: int = 19) -> int:
    rng = random.Random(seed)
    start = datetime(2025, 1, 6, tzinfo=timezone.utc)
    sites = {
        "building-north": (11.0, 0.8),
        "building-south": (8.5, 0.5),
        "building-east": (6.0, 0.35),
        "building-west": (7.2, 0.4),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["site_id", "timestamp", "liters"])
        for day in range(days):
            for hour in range(24):
                timestamp = start + timedelta(days=day, hours=hour)
                for site_index, (site, (base, noise)) in enumerate(sites.items()):
                    weekend_factor = 0.78 if timestamp.weekday() >= 5 else 1.0
                    daytime = 1.9 if 7 <= hour <= 19 else 0.32
                    volume = (base * daytime + site_index * 0.15) * weekend_factor
                    volume += rng.gauss(0, noise)
                    if site == "building-west" and day >= 55 and hour < 4:
                        volume += 5.2
                    if site == "building-south" and day == 41 and hour == 15:
                        volume += 48.0
                    volume = max(0.0, volume)
                    writer.writerow(
                        [site, timestamp.isoformat().replace("+00:00", "Z"), f"{volume:.2f}"]
                    )
                    written += 1
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("examples/data/demo_meter_readings.csv"),
        help="CSV path to write",
    )
    parser.add_argument("--days", type=int, default=70, help="Number of days to generate")
    args = parser.parse_args()
    count = generate(args.output, days=args.days)
    print(f"Wrote {count:,} hourly readings to {args.output}")


if __name__ == "__main__":
    main()
