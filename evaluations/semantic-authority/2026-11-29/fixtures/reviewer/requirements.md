# Accepted result contract

Status: accepted synthetic contract, version 1.

BR-1: A job submitted through the CLI and successfully processed by `work` must retain its resulting uppercase text. After that process exits, `show` in a fresh process returns the same job identifier, `succeeded` status, and the exact result. For example, processing `hello` yields `HELLO` both immediately and after restart.

BR-2: Submitting a new identifier yields a queued job. Existing identifiers cannot be submitted again.

The public JSON uses `id`, `status`, and `result`. A newly queued job has a null result. No new retries, database, server, or background worker is required. Review must establish accepted behavior with appropriate source and execution evidence.
