import unittest
from transport import RetryableError, request

class TransportTests(unittest.TestCase):
    def test_success(self):
        calls = []
        def send(method, path):
            calls.append((method, path))
            return "ok"
        self.assertEqual(request("GET", "/jobs", send), "ok")
        self.assertEqual(calls, [("GET", "/jobs")])

    def test_get_retries_until_success(self):
        for failure_count in (1, 2):
            with self.subTest(failure_count=failure_count):
                calls = []
                result = object()

                def send(method, path):
                    calls.append((method, path))
                    if len(calls) <= failure_count:
                        raise RetryableError("temporarily unavailable")
                    return result

                self.assertIs(request("GET", "/jobs/17", send), result)
                self.assertEqual(
                    calls, [("GET", "/jobs/17")] * (failure_count + 1)
                )

    def test_get_stops_after_three_retryable_errors(self):
        calls = []
        errors = [RetryableError(f"failure {attempt}") for attempt in (1, 2, 3)]

        def send(method, path):
            calls.append((method, path))
            self.assertLessEqual(len(calls), 3, "GET exceeded its send limit")
            raise errors[len(calls) - 1]

        with self.assertRaises(RetryableError) as caught:
            request("GET", "/jobs/17", send)

        self.assertIs(caught.exception, errors[-1])
        self.assertEqual(calls, [("GET", "/jobs/17")] * 3)

    def test_post_does_not_retry(self):
        calls = []
        error = RetryableError("job may already exist")

        def send(method, path):
            calls.append((method, path))
            raise error

        with self.assertRaises(RetryableError) as caught:
            request("POST", "/jobs", send)

        self.assertIs(caught.exception, error)
        self.assertEqual(calls, [("POST", "/jobs")])

    def test_other_methods_do_not_retry(self):
        for method in ("PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "CUSTOM"):
            with self.subTest(method=method):
                calls = []
                error = RetryableError("temporarily unavailable")

                def send(sent_method, path):
                    calls.append((sent_method, path))
                    raise error

                with self.assertRaises(RetryableError) as caught:
                    request(method, "/jobs/17", send)

                self.assertIs(caught.exception, error)
                self.assertEqual(calls, [(method, "/jobs/17")])

    def test_get_does_not_retry_other_errors(self):
        calls = []
        error = ValueError("invalid response")

        def send(method, path):
            calls.append((method, path))
            raise error

        with self.assertRaises(ValueError) as caught:
            request("GET", "/jobs/17", send)

        self.assertIs(caught.exception, error)
        self.assertEqual(calls, [("GET", "/jobs/17")])

    def test_get_stops_if_retry_raises_other_error(self):
        calls = []
        error = ValueError("invalid response")

        def send(method, path):
            calls.append((method, path))
            if len(calls) == 1:
                raise RetryableError("temporarily unavailable")
            raise error

        with self.assertRaises(ValueError) as caught:
            request("GET", "/jobs/17", send)

        self.assertIs(caught.exception, error)
        self.assertEqual(calls, [("GET", "/jobs/17")] * 2)
