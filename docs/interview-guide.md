# FlowSentry — Interview Guide

## One-minute introduction

“FlowSentry is a local-first analytics tool for interval water-meter data. It audits CSV quality, compares each measurement with a same-hour-of-week baseline, identifies unusually high usage, and looks for repeated overnight flow and sustained demand shifts. The results include per-site signal components, a screening score, and an offline HTML report with JSON and Markdown outputs. I chose robust peer comparisons because water demand changes by hour and weekday, and I label the findings as inspection candidates rather than confirmed leaks.”

## What problem does it solve?

Building teams often have a large set of meter readings but no simple way to prioritize which site to inspect. FlowSentry turns raw interval data into a short review queue while retaining the context behind each signal.

## Why use a same-hour-of-week baseline?

A single average can label ordinary morning demand as unusual. Comparing Monday at 08:00 with other observed Monday 08:00 intervals gives a more relevant peer group. The median and median absolute deviation are less sensitive to one exceptional interval than the mean and standard deviation.

## How does the overnight-flow signal work?

For each date, the tool checks whether hourly readings at 00:00, 01:00, 02:00, and 03:00 UTC all exceed a configurable volume threshold. It then looks for consecutive dates meeting that rule. This favors persistent behavior over a one-night spike. A leak is only one possible explanation; irrigation, cleaning, or equipment cycles can produce the same pattern.

## How is the site score calculated?

The 0–100 score combines three bounded components: anomaly frequency, length of the overnight-flow streak, and positive recent demand change. The report shows those components separately. The score is a review-priority heuristic, not a calibrated probability of failure.

## What are the main limitations?

- The tool expects interval volumes, not cumulative meter counters.
- Hour-of-week comparisons are unreliable when the history is short or timestamps are inconsistent.
- A timezone offset is honored, but daylight-saving and building-local schedules require deliberate data preparation.
- A usage pattern cannot identify its physical cause.
- Annualized excess assumes the observed recent difference persists; it is not a promised saving.

## Why generate a synthetic dataset?

The demo is deterministic and contains ordinary weekly patterns, an injected high-usage interval, and a persistent overnight-flow change at one meter. This lets a reviewer see whether the pipeline exposes its intended signals without sharing real building data.

## Trade-offs

I kept ingestion and report generation dependency-free so the project is easy to run offline. That means the HTML report uses a compact static layout instead of relying on a remote charting service. For a production deployment, I would add validated meter metadata and operator feedback before calibrating the thresholds.

## Follow-up improvements

1. Add meter-specific operating schedules to avoid flagging known overnight processes.
2. Evaluate alert precision with labeled inspection outcomes.
3. Support cumulative-counter inputs with explicit reset and rollover handling.
4. Add privacy-aware multi-site aggregation for campus-level benchmarking.
