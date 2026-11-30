# Research note N-1

Synthetic investigator note, 2026-11-02. Source: U-1.

The zero-attempt defect is localized to a truthiness filter in the JSON projection; the accepted correction is clear and independent of restart handling.

Hypothesis for discussion: automatic retry after restart may reduce manual recovery. This is an assumption for a future product choice, not an accepted requirement. Current implementation retries only when explicitly requested.
