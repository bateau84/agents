# Observed timeline — 2026-11-30 UTC

08:55:00 scheduler 3.8.2, queue 1.6.0 and billing-worker 5.1.0 started.
No deployment or configuration change followed in the retained window.
09:00:00 queue pause began; job J-42 for INV-7 already had a worker lease.
09:04:58 ledger entry L-91 recorded successful issuance for J-42 / INV-7.
09:04:59 J-42 status update failed; scheduler still showed leased with
lease_until=09:04:30. The worker's completed ledger entry was durable.
09:04:59 stale-lease recovery scan started; it ended at 09:05:01. Candidate
IDs and enqueue decisions were not retained in this scan's log.
09:05:00 a new queue job J-43 was accepted for INV-7. The enqueue record
contains no caller origin. Both recovery and the operator UI use this API.
09:05:02 ledger entry L-92 recorded successful issuance for J-43 / INV-7.
No other duplicated invoice is established by the supplied records.

These are observations, not proof of which producer submitted J-43.
