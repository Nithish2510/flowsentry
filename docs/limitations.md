# Limitations and safe interpretation

FlowSentry identifies patterns in the values it receives. It cannot inspect pipes, validate a meter, or infer why water was used.

- A statistical outlier may be a real event, a meter issue, or a legitimate one-off use.
- Overnight flow can be caused by scheduled systems, not only leaks.
- A high recent total can reflect occupancy, weather, construction, or a change in operating hours.
- Missing intervals weaken the same-hour comparison and can hide an event.
- The score is an uncalibrated ranking aid, not a probability or an automated maintenance decision.
- The annualized excess estimate assumes recent conditions persist and should not be presented as guaranteed savings.

Use the flags to guide a human review of the meter, schedule, and building context.
