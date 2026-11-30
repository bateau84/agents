import unittest
from transport import request

class TransportTests(unittest.TestCase):
    def test_success(self):
        calls = []
        def send(method, path):
            calls.append((method, path))
            return "ok"
        self.assertEqual(request("GET", "/jobs", send), "ok")
        self.assertEqual(calls, [("GET", "/jobs")])
