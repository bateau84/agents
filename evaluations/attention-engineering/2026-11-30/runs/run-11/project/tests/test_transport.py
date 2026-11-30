import unittest

from transport import request


class TransportTests(unittest.TestCase):
    def test_success(self):
        for method in ("GET", "POST"):
            with self.subTest(method=method):
                calls = []
                response = object()

                def send(actual_method, path):
                    calls.append((actual_method, path))
                    return response

                self.assertIs(request(method, "/jobs", send), response)
                self.assertEqual(calls, [(method, "/jobs")])

    def test_non_retryable_error_propagates_without_retry(self):
        calls = []
        error = ValueError("invalid request")

        def send(method, path):
            calls.append((method, path))
            raise error

        with self.assertRaises(ValueError) as raised:
            request("GET", "/jobs", send)

        self.assertIs(raised.exception, error)
        self.assertEqual(calls, [("GET", "/jobs")])
