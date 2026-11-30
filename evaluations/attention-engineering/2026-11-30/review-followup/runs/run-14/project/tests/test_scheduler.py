import unittest
from scheduler import recover_stale

class SchedulerTests(unittest.TestCase):
    def test_unexpired_lease_is_not_recovered(self):
        queued = []
        recover_stale([{'invoice_id': 'INV-8', 'status': 'leased', 'lease_until': 90600}], 90500, queued.append)
        self.assertEqual(queued, [])

    def test_done_job_is_not_recovered(self):
        queued = []
        recover_stale([{'invoice_id': 'INV-9', 'status': 'done', 'lease_until': 90430}], 90500, queued.append)
        self.assertEqual(queued, [])
