# Architecture

FlowSentry follows a small, inspectable pipeline:

1. ingest.py parses CSV records, normalizes timestamps to UTC, rejects unusable rows, and records every rejection category.
2. model.py defines the immutable reading record used by analytics.
3. analytics.py groups readings by site, computes peer baselines and daily aggregates, then emits anomaly details and per-site summaries.
4. report.py renders the same result object as standalone HTML and Markdown.
5. cli.py validates options, writes JSON, and coordinates the end-to-end run.

The analytics layer accepts ordinary Python records and returns dictionaries made of JSON-safe values. That keeps it easy to embed in a notebook or a scheduled batch job later.

## Design choices

- Keep parsing, analytics, and rendering separate so a bad CSV row cannot be hidden by a chart.
- Preserve every scoring component in the result so the final label can be reviewed.
- Use the standard library to make local execution predictable.
- Produce static artifacts so reviewers do not need a running service.
