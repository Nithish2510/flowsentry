# Contributing

Thanks for taking an interest in FlowSentry.

## Before proposing a change

- Keep the default runtime dependency-free.
- Preserve the row-level quality audit when changing ingestion.
- Document changes to thresholds, time windows, or score weights in docs/methodology.md.
- Keep report text careful: a flag is evidence for investigation, not confirmation of a leak.

## Development

~~~bash
python -m pip install -e .
python examples/generate_demo.py --output examples/data/demo_meter_readings.csv
flowsentry analyze examples/data/demo_meter_readings.csv --output-dir reports/demo
~~~

Please include a short explanation of the question your change answers and an example of the resulting output.
