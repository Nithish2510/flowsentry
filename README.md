# FlowSentry

**Find unusual water use before it becomes a month-end surprise.**

FlowSentry is a local-first Python project for exploring interval water-meter data. It looks for usage spikes relative to an hour-of-week baseline, repeated overnight flow that may deserve a leak inspection, and sustained changes in daily demand. Each finding carries its input counts and a plain-language explanation; the tool writes an offline HTML report, JSON results, and a Markdown summary.

It is a transparent screening aid for building operators, campus teams, and data-science portfolios. A statistical flag is a prompt to inspect a meter or site, not proof of a leak.

## What makes it useful

- **Three signals in one run:** isolated usage anomalies, repeated overnight flow, and recent demand shifts.
- **Context-aware baselines:** compare a reading with observations from the same hour of the week instead of one global average.
- **Auditable data handling:** count invalid rows and duplicate site timestamps instead of silently hiding them.
- **Explainable site score:** show the anomaly, night-flow, and demand-shift components behind every 0–100 screening score.
- **Local and portable:** no database, API key, telemetry, or runtime dependency outside the Python standard library.
- **Decision-ready output:** produce HTML for a quick review and JSON/Markdown for follow-up analysis.

## Project structure

~~~text
flowsentry/
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── docs/
│   ├── architecture.md
│   ├── data-dictionary.md
│   ├── interview-guide.md
│   ├── limitations.md
│   └── methodology.md
├── examples/
│   └── generate_demo.py
└── src/flowsentry/
    ├── __init__.py
    ├── __main__.py
    ├── analytics.py
    ├── cli.py
    ├── ingest.py
    ├── model.py
    └── report.py
~~~

## Requirements

- Python 3.10 or newer
- No runtime third-party packages

## Quick start

From the project root, create a deterministic sample and analyze it:

~~~bash
python examples/generate_demo.py --output examples/data/demo_meter_readings.csv
python -m pip install -e .
flowsentry analyze examples/data/demo_meter_readings.csv --output-dir reports/demo
~~~

For editable source without installation, use PYTHONPATH:

~~~bash
# macOS / Linux
PYTHONPATH=src python -m flowsentry analyze examples/data/demo_meter_readings.csv --output-dir reports/demo

# PowerShell
$env:PYTHONPATH = "src"
python -m flowsentry analyze examples/data/demo_meter_readings.csv --output-dir reports/demo
~~~

The command creates an HTML report, JSON results, and a Markdown summary in the output directory. Open the HTML file in a browser; it needs no server or internet connection.

## Analyze your own readings

One row should represent the water volume used during the interval ending at the timestamp. Hourly interval data is recommended because overnight and hour-of-week comparisons use the timestamp's hour.

~~~bash
flowsentry analyze building_meters.csv \
  --site-col meter_id \
  --timestamp-col interval_end \
  --volume-col liters \
  --output-dir reports/building
~~~

Available options:

- **--site-col:** site or meter identifier column (default: site_id)
- **--timestamp-col:** ISO-8601 timestamp column (default: timestamp)
- **--volume-col:** non-negative interval volume column (default: liters)
- **--min-baseline-samples:** minimum peer observations for anomaly scoring (default: 4)
- **--anomaly-threshold:** MAD-scaled high-usage threshold (default: 3.5)
- **--night-flow-liters:** minimum hourly flow considered continuous at night (default: 2.0)
- **--output-dir:** output directory (default: reports/flowsentry)

Naive timestamps are interpreted as UTC. Timestamps with an explicit offset are converted to UTC before their hour-of-week is calculated.

## How to read the results

- **Usage anomaly:** a high interval compared with the same hour and weekday across the observed history. Review the exact value, peer median, and robust deviation score.
- **Overnight-flow streak:** consecutive dates with hourly readings at 00:00, 01:00, 02:00, and 03:00 UTC, each at or above the configured threshold. This can indicate a leak, but scheduled processes can look similar.
- **Demand shift:** compares the mean daily volume in the latest seven calendar days with the preceding 28 calendar days when there are enough observed dates.
- **Screening score:** weighted combination of anomaly rate, overnight-flow streak, and positive demand shift. It prioritizes review; it is not a probability.
- **Estimated annual excess:** annualizes the observed recent-vs-prior daily difference when a comparison is available. Treat it as a rough scale estimate, not a savings guarantee.

See the [methodology](docs/methodology.md) and [limitations](docs/limitations.md) before acting on a flag.

## Interview-ready summary

> I built FlowSentry, a Python tool that screens interval water-meter readings for unusual use. It compares each reading with the same hour of the week, looks for repeated overnight flow, and checks whether recent daily demand has shifted. I made the ingestion audit explicit and kept the score explainable, so an operator can see which signals contributed. The report is generated offline as HTML, JSON, and Markdown. I describe the output as an inspection aid because meter anomalies alone cannot confirm a physical leak.

## License

MIT. See [LICENSE](LICENSE).
