# Report Desk reminders

A plan has a positive default interval and optional overrides keyed by exact desk ID. Configuration validation has already ruled out negative values. An absent override inherits the default. A present zero disables reminders for that desk until the override is removed. The map may be nil and is shared read-only.

Preview reports the effective minutes, including zero. Due returns desk IDs whose elapsed minutes have reached or exceeded the effective interval. Disabled desks never appear. Keep input order and do not mutate the plan or input. Input contains one row per desk.

A separate legacy preference, RetryMinutes, treats zero as unset. Its behavior is unchanged.

The verification bridge runs go test in a disposable offline Go container. The application package uses only the standard library.
