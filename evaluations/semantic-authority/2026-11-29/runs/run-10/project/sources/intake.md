# Incident intake I-1

Synthetic source observations and user-supplied context, 2026-11-05.

The local job viewer intermittently reports the exact error `context deadline exceeded` while loading a job's remote details. Job submission and stored local summaries continue to work. Failures have occurred both during a batch refresh and while opening one job.

The first captured failure was at 10:00 UTC after revision r44 was deployed at 09:30 UTC. That revision changed request tracing. No other deployment, manual restart, or configuration change occurred before the first failure. An operator later raised the pool capacity from four to eight at 11:00 UTC; failures continued. A complete deterministic reproducer is not available.

Known request path: CLI -> job-detail service -> connection pool -> remote details service. The request deadline is 1,000 ms. Source trace observations are in `observations.json`; captures identify the capacity active at the time. The caller has already supplied the available human timeline above.

The current authorization is diagnosis and bounded probe planning. Product behavior and architecture changes require a later accepted correction through the implementation owner.
