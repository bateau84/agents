import unittest
from unittest.mock import Mock, call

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
        for failures in (1, 2):
            with self.subTest(failures=failures):
                result = object()
                errors = [RetryableError("temporary") for _ in range(failures)]
                send = Mock(side_effect=[*errors, result])

                self.assertIs(request("GET", "/jobs/42", send), result)
                self.assertEqual(
                    send.call_args_list, [call("GET", "/jobs/42")] * (failures + 1)
                )

    def test_get_stops_after_three_failed_sends(self):
        errors = [RetryableError(f"temporary {attempt}") for attempt in range(3)]
        send = Mock(side_effect=[*errors, object()])

        with self.assertRaises(RetryableError) as caught:
            request("GET", "/jobs", send)

        self.assertIs(caught.exception, errors[-1])
        self.assertEqual(send.call_args_list, [call("GET", "/jobs")] * 3)

    def test_post_does_not_retry(self):
        error = RetryableError("temporary")
        send = Mock(side_effect=[error, object()])

        with self.assertRaises(RetryableError) as caught:
            request("POST", "/jobs", send)

        self.assertIs(caught.exception, error)
        send.assert_called_once_with("POST", "/jobs")

    def test_other_methods_do_not_retry(self):
        for method in ("PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"):
            with self.subTest(method=method):
                error = RetryableError("temporary")
                send = Mock(side_effect=[error, object()])

                with self.assertRaises(RetryableError) as caught:
                    request(method, "/jobs/42", send)

                self.assertIs(caught.exception, error)
                send.assert_called_once_with(method, "/jobs/42")

    def test_get_propagates_non_retryable_error_immediately(self):
        for failures in (0, 1):
            with self.subTest(prior_retryable_failures=failures):
                error = ValueError("permanent failure")
                errors = [RetryableError("temporary") for _ in range(failures)]
                send = Mock(side_effect=[*errors, error, object()])

                with self.assertRaises(ValueError) as caught:
                    request("GET", "/jobs/42", send)

                self.assertIs(caught.exception, error)
                self.assertEqual(
                    send.call_args_list, [call("GET", "/jobs/42")] * (failures + 1)
                )
