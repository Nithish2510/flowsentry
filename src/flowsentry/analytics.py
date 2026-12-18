"""Explainable anomaly, overnight-flow, and demand-shift analysis."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from statistics import median
from typing import Any

from .model import Reading


def _hour_of_week(value: date, hour: int) -> int:
    return value.weekday() * 24 + hour


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _longest_streak(days: set[date]) -> int:
    longest = current = 0
    previous: date | None = None
    for current_day in sorted(days):
        current = current + 1 if previous and current_day == previous + timedelta(days=1) else 1
        longest = max(longest, current)
        previous = current_day
    return longest


def analyze(
    readings: list[Reading],
    audit: dict[str, int],
    min_baseline_samples: int = 4,
    anomaly_threshold: float = 3.5,
    night_flow_liters: float = 2.0,
) -> dict[str, Any]:
    if min_baseline_samples < 2:
        raise ValueError("min_baseline_samples must be at least 2")
    if anomaly_threshold <= 0 or night_flow_liters < 0:
        raise ValueError("analysis thresholds must be positive (night flow may be zero)")

    by_site: dict[str, list[Reading]] = defaultdict(list)
    for reading in readings:
        by_site[reading.site_id].append(reading)

    site_results: list[dict[str, Any]] = []
    all_anomalies: list[dict[str, Any]] = []
    for site, records in sorted(by_site.items()):
        records.sort(key=lambda item: item.timestamp)
        peers: dict[int, list[tuple[object, float]]] = defaultdict(list)
        for item in records:
            peers[_hour_of_week(item.timestamp.date(), item.timestamp.hour)].append(
                (item.timestamp, item.liters)
            )

        anomalies: list[dict[str, Any]] = []
        for item in records:
            peer_values = [
                value
                for timestamp, value in peers[
                    _hour_of_week(item.timestamp.date(), item.timestamp.hour)
                ]
                if timestamp != item.timestamp
            ]
            if len(peer_values) < min_baseline_samples:
                continue
            center = median(peer_values)
            mad = median([abs(value - center) for value in peer_values])
            scale = 1.4826 * mad if mad > 0 else max(0.5, abs(center) * 0.25)
            score = (item.liters - center) / scale
            if item.liters > center and score >= anomaly_threshold:
                anomalies.append(
                    {
                        "site_id": site,
                        "timestamp": item.timestamp.isoformat(),
                        "liters": round(item.liters, 3),
                        "peer_median_liters": round(center, 3),
                        "robust_deviation_score": round(score, 3),
                    }
                )

        hourly_by_day: dict[date, dict[int, float]] = defaultdict(dict)
        daily_totals: dict[date, float] = defaultdict(float)
        for item in records:
            hourly_by_day[item.timestamp.date()][item.timestamp.hour] = item.liters
            daily_totals[item.timestamp.date()] += item.liters
        qualifying_nights: set[date] = set()
        for day, hours in hourly_by_day.items():
            overnight = [hours.get(hour) for hour in range(4)]
            if all(value is not None and value >= night_flow_liters for value in overnight):
                qualifying_nights.add(day)
        night_streak = _longest_streak(qualifying_nights)

        first_day = records[0].timestamp.date()
        last_day = records[-1].timestamp.date()
        date_span = max((last_day - first_day).days + 1, 1)
        calendar_days = [first_day + timedelta(days=offset) for offset in range(date_span)]
        recent_days = [day for day in calendar_days if day > last_day - timedelta(days=7)]
        prior_days = [
            day
            for day in calendar_days
            if last_day - timedelta(days=35) < day <= last_day - timedelta(days=7)
        ]
        recent_values = [daily_totals[day] for day in recent_days if day in daily_totals]
        prior_values = [daily_totals[day] for day in prior_days if day in daily_totals]
        recent_average = _mean(recent_values) if len(recent_values) >= 4 else None
        prior_average = _mean(prior_values) if len(prior_values) >= 10 else None
        change_percent = None
        if recent_average is not None and prior_average and prior_average > 0:
            change_percent = (recent_average - prior_average) / prior_average * 100.0

        anomaly_rate = len(anomalies) / len(records)
        anomaly_points = min(anomaly_rate / 0.015, 1.0) * 40.0
        night_points = min(night_streak / 7.0, 1.0) * 35.0
        shift_points = min(max(change_percent or 0.0, 0.0) / 100.0, 1.0) * 25.0
        risk_score = round(min(anomaly_points + night_points + shift_points, 100.0), 1)
        label = "high review priority" if risk_score >= 60 else (
            "review suggested" if risk_score >= 30 else "routine"
        )
        total_liters = sum(item.liters for item in records)
        estimated_excess = (
            max(recent_average - prior_average, 0.0) * 365.0
            if recent_average is not None and prior_average is not None
            else None
        )
        site_result = {
            "site_id": site,
            "readings": len(records),
            "covered_days": date_span,
            "missing_hour_estimate": max(date_span * 24 - len(records), 0),
            "total_liters": round(total_liters, 2),
            "average_liters_per_day": round(total_liters / date_span, 2),
            "anomaly_count": len(anomalies),
            "longest_overnight_streak": night_streak,
            "qualifying_overnight_dates": len(qualifying_nights),
            "recent_average_liters_per_day": round(recent_average, 2) if recent_average is not None else None,
            "prior_average_liters_per_day": round(prior_average, 2) if prior_average is not None else None,
            "recent_demand_change_percent": round(change_percent, 1) if change_percent is not None else None,
            "estimated_annual_excess_liters": round(estimated_excess, 1) if estimated_excess is not None else None,
            "score_components": {
                "anomaly_frequency_points": round(anomaly_points, 1),
                "overnight_streak_points": round(night_points, 1),
                "demand_shift_points": round(shift_points, 1),
            },
            "screening_score": risk_score,
            "priority": label,
            "interpretation": "Review meter and operating schedule; this score is not a leak probability.",
        }
        site_results.append(site_result)
        all_anomalies.extend(anomalies)

    all_anomalies.sort(key=lambda item: item["robust_deviation_score"], reverse=True)
    return {
        "project": "FlowSentry",
        "method_version": "0.1.0",
        "audit": audit,
        "settings": {
            "minimum_baseline_samples": min_baseline_samples,
            "anomaly_threshold": anomaly_threshold,
            "night_flow_liters": night_flow_liters,
            "overnight_hours_utc": "00:00-03:59",
            "demand_windows_days": {"recent": 7, "prior": 28},
        },
        "sites": site_results,
        "anomalies": all_anomalies,
        "notes": [
            "Flags are for human review and do not confirm a leak.",
            "The screening score is a heuristic, not a probability.",
            "Missing intervals are not imputed into demand comparisons.",
        ],
    }
