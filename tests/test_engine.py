import unittest
from aaf.engine import DemoEngine, ValidationError
class DemoTests(unittest.TestCase):
    def setUp(self):self.e=DemoEngine();self.r=self.e.create("owner1","DemoPet","Ate less at breakfast")
    def test_initial_state(self):self.assertEqual(self.r["state"],"pending_approval")
    def test_authorized_approval(self):self.assertTrue(self.e.approve(self.r["id"],"owner1")["tool_result"]["created"])
    def test_no_external_effect(self):self.assertFalse(self.e.approve(self.r["id"],"owner1")["tool_result"]["external_effect"])
    def test_wrong_actor_blocked(self):
        with self.assertRaises(ValidationError):self.e.approve(self.r["id"],"intruder")
    def test_duplicate_approval_blocked(self):
        self.e.approve(self.r["id"],"owner1")
        with self.assertRaises(ValidationError):self.e.approve(self.r["id"],"owner1")
    def test_reject_blocks_execution(self):
        self.e.reject(self.r["id"],"owner1")
        with self.assertRaises(ValidationError):self.e.approve(self.r["id"],"owner1")
    def test_event_hash_chain(self):self.assertTrue(self.e.verify_chain())
    def test_tamper_detected(self):
        self.e.events[0]["actor"]="intruder";self.assertFalse(self.e.verify_chain())
    def test_empty_rejected(self):
        with self.assertRaises(ValidationError):self.e.create("","p","o")
    def test_unknown_id_rejected(self):
        with self.assertRaises(ValidationError):self.e.approve("missing","owner1")
if __name__=="__main__":unittest.main()
