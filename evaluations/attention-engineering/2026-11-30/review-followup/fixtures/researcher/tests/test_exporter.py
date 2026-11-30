import unittest
from exporter import export_jsonl

class ExportTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(export_jsonl(iter(())), '')

    def test_order_unicode_and_newlines(self):
        rows = ({'index': n, 'label': 'blå'} for n in range(2))
        self.assertEqual(export_jsonl(rows), '{"index": 0, "label": "blå"}\n{"index": 1, "label": "blå"}\n')
