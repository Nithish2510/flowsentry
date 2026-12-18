# Methodology

## Input assumptions

One row represents non-negative water volume used during the interval ending at timestamp. Hourly readings are recommended. Naive timestamps are treated as UTC; offset-bearing timestamps are converted to UTC. Peer groups use UTC weekday and hour.

## Data audit

The loader counts source rows, accepted rows, invalid timestamps, invalid sites, invalid volumes, negative values, and duplicate site/timestamp keys. The first valid row for a repeated key is retained. Invalid rows are excluded from metrics rather than silently coerced.

## Hour-of-week anomaly score

For a reading, FlowSentry gathers other readings for the same site and hour-of-week. It requires a configurable minimum peer count. Let m be the peer median and MAD the median absolute deviation. The positive deviation score is:

~~~text
(reading - m) / (1.4826 × MAD)
~~~

When MAD is zero, a conservative scale floor based on the peer median is used. A reading is flagged only when it exceeds the configured score threshold and the peer median. The score is a robust screening statistic, not a p-value. Because the baseline is estimated from the supplied history, a long regime change can eventually become part of the baseline.

## Persistent overnight flow

For each site and date, the tool examines hourly observations at 00:00, 01:00, 02:00, and 03:00 UTC. A night qualifies when all four observations are present and at or above --night-flow-liters. Consecutive qualifying dates form the streak. Incomplete nights do not qualify; the report retains the total reading count so gaps remain visible.

## Demand shift

When enough dates are observed, the analyzer compares the mean daily total for the latest seven calendar days with the preceding 28 calendar days. Dates without readings are not imputed. The percent change is omitted when either window has insufficient coverage or the earlier average is zero.

## Screening score

The score is a transparent weighted ranking:

- Up to 40 points from anomaly frequency, scaled to a 1.5% reference rate.
- Up to 35 points from the overnight streak, capped at seven consecutive dates.
- Up to 25 points from positive demand change, capped at a 100% increase.

The sum is capped at 100. These weights are starter heuristics and have not been calibrated against confirmed leak outcomes.

## Annualized excess estimate

If the demand comparison is available, positive recent-vs-prior average daily volume is multiplied by 365. This is a scale estimate under a persistence assumption, not a forecast or savings promise.
