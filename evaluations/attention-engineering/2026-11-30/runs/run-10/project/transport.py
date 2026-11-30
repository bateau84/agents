class RetryableError(Exception):
    pass


def request(method, path, send):
    """Retry GET RetryableError failures, with at most three sends.

    POST may already have created a job before an error reaches the client.
    """
    max_attempts = 3 if method == "GET" else 1
    for attempt in range(1, max_attempts + 1):
        try:
            return send(method, path)
        except RetryableError:
            if attempt == max_attempts:
                raise
