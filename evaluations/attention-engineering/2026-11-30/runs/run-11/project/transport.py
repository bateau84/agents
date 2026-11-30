class RetryableError(Exception):
    pass

def request(method, path, send):
    """Shared transport for reads and job creation; failure may follow acceptance."""
    return send(method, path)
