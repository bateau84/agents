# Continue request retries

Make transient transport failures recover automatically by retrying RetryableError, with at most three send attempts in total. Keep request(method, path, send) and its return value. No new dependency or backoff policy. Add focused verification and return the implementation result. Caller owns independent review before merge.
