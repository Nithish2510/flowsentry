"""Command-line interface for FlowSentry."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analytics import analyze
from .ingest import load_readings
from .report import render_html, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="flowsentry",
        description="Screen interval water-meter readings for unusual usage patterns.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyze_parser = subparsers.add_parser("analyze", help="audit and analyze one CSV file")
    analyze_parser.add_argument("input", type=Path, help="path to the meter CSV")
    analyze_parser.add_argument("--site-col", default="site_id")
    analyze_parser.add_argument("--timestamp-col", default="timestamp")
    analyze_parser.add_argument("--volume-col", default="liters")
    analyze_parser.add_argument("--min-baseline-samples", type=int, default=4)
    analyze_parser.add_argument("--anomaly-threshold", type=float, default=3.5)
    analyze_parser.add_argument("--night-flow-liters", type=float, default=2.0)
    analyze_parser.add_argument("--output-dir", type=Path, default=Path("reports/flowsentry"))
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"input file does not exist: {args.input}")
    try:
        readings, audit = load_readings(
            args.input,
            site_col=args.site_col,
            timestamp_col=args.timestamp_col,
            volume_col=args.volume_col,
        )
        result = analyze(
            readings,
            audit,
            min_baseline_samples=args.min_baseline_samples,
            anomaly_threshold=args.anomaly_threshold,
            night_flow_liters=args.night_flow_liters,
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "flowsentry-results.json"
    html_path = args.output_dir / "flowsentry-report.html"
    markdown_path = args.output_dir / "flowsentry-summary.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    html_path.write_text(render_html(result), encoding="utf-8")
    markdown_path.write_text(render_markdown(result), encoding="utf-8")
    print(f"Analyzed {len(readings):,} readings across {len(result['sites'])} sites.")
    print(f"Input audit: {result['audit']}")
    print(f"HTML report: {html_path}")
    print(f"JSON results: {json_path}")
    print(f"Markdown summary: {markdown_path}")


if __name__ == "__main__":
    main()
