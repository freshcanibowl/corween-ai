import unittest
from concurrent.futures import ThreadPoolExecutor
from aaf.engine import DemoEngine, ValidationError
from aaf.tools import MockReminderTool

class Build02Tests(unittest.TestCase):
    def setUp(self):
        self.tool = MockReminderTool()
        self.e = DemoEngine(tool=self.tool)
        self.r = self.e.create('demo', 'Pika', 'Ate less', 'unique-a')
        self.rid = self.r['id']

    def test_create_retry_is_idempotent(self):
        again = self.e.create('demo', 'Pika', 'Ate less', 'unique-a')
        self.assertEqual(again['id'], self.rid)
        self.assertEqual(len(self.e.events), 1)

    def test_key_conflict_rejected(self):
        with self.assertRaises(ValidationError):
            self.e.create('demo', 'Pika', 'Other', 'unique-a')

    def test_same_key_different_owner_allowed(self):
        other = self.e.create('demo2','Pika','Ate less','unique-a')
        self.assertNotEqual(other['id'], self.rid)

    def test_invalid_keys(self):
        for key in ('', 'x'*129, 12):
            with self.assertRaises(ValidationError):
                self.e.create('demo','Pika','Ate less',key)

    def test_receipt_is_synthetic(self):
        done = self.e.approve(self.rid,'demo')
        self.assertEqual(done['state'], 'completed')
        self.assertFalse(done['tool_result']['external_effect'])
        self.assertEqual(len(self.tool.calls),1)

    def test_failure_is_fail_closed(self):
        self.tool.fail = True
        result = self.e.approve(self.rid,'demo')
        self.assertEqual(result['state'],'tool_failed')
        self.assertIsNone(result['tool_result'])
        with self.assertRaises(ValidationError):
            self.e.approve(self.rid,'demo')
        self.assertTrue(self.e.verify_chain())

    def test_concurrent_approve_single_effect(self):
        def call(_):
            try:
                return self.e.approve(self.rid,'demo')['state']
            except ValidationError:
                return 'blocked'
        with ThreadPoolExecutor(max_workers=12) as pool:
            states = list(pool.map(call, range(50)))
        self.assertEqual(states.count('completed'), 1)
        self.assertEqual(states.count('blocked'), 49)
        self.assertEqual(len(self.tool.calls), 1)
        self.assertTrue(self.e.verify_chain())

    def test_snapshot_not_mutable(self):
        self.r['state'] = 'completed'
        self.assertEqual(self.e.requests[self.rid]['state'],'pending_approval')

    def test_rejected_never_calls_tool(self):
        self.e.reject(self.rid, 'demo')
        self.assertEqual(len(self.tool.calls),0)

    def test_tamper_head_detected(self):
        self.e.head = 'e'*64
        self.assertFalse(self.e.verify_chain())

    def test_property_transitions_generated(self):
        # Deterministic generated cases, no third-party dependencies.
        for i in range(200):
            engine = DemoEngine()
            owner = f'owner-{i}'
            rec = engine.create(owner, f'pet-{i}', f'observation-{i}')
            if i % 2:
                self.assertEqual(engine.reject(rec['id'],owner)['state'],'rejected')
                self.assertIsNone(engine.requests[rec['id']]['tool_result'])
            else:
                out = engine.approve(rec['id'],owner)
                self.assertEqual(out['state'],'completed')
                self.assertFalse(out['tool_result']['external_effect'])
            self.assertTrue(engine.verify_chain())

    def test_wrong_actor_leaves_state_unchanged(self):
        with self.assertRaises(ValidationError):
            self.e.reject(self.rid,'attacker')
        self.assertEqual(self.e.requests[self.rid]['state'],'pending_approval')

if __name__ == '__main__': unittest.main()
