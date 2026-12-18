# Data dictionary

## Input

| Field | Required | Meaning |
| --- | --- | --- |
| site_id | Yes | Stable meter, building, or site identifier. |
| timestamp | Yes | End of the measurement interval, preferably hourly; ISO-8601 is recommended. |
| liters | Yes | Non-negative volume used during that interval, in liters. |

Column names can be changed with CLI flags. A missing site, invalid timestamp, invalid number, or negative volume is counted in the ingestion audit and excluded from the analysis. A repeated (site_id, timestamp) is counted as a duplicate; the first valid row is kept.

## Result

| Field | Meaning |
| --- | --- |
| total_liters | Sum of accepted interval volumes for the site. |
| average_liters_per_day | Total volume divided by covered calendar days. |
| anomaly_count | Number of high readings over the configured peer threshold. |
| longest_overnight_streak | Maximum consecutive date count meeting the overnight-flow rule. |
| recent_demand_change_percent | Recent daily average relative to the preceding comparison window. |
| screening_score | Weighted 0–100 review-priority score, not a probability. |
| estimated_annual_excess_liters | Approximate annualized positive demand difference, when comparable windows exist. |
