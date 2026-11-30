class RetryableError(Exception):
    pass


def request(method, path, send):
    """Retry GET on RetryableError, allowing at most three total sends.

    Other methods may have taken effect before a failure reaches the caller.
    """
    attempts = 3 if method == "GET" else 1
    for attempt in range(attempts):
        try:
            return send(method, path)
        except RetryableError:
            if attempt == attempts - 1:
                raise
