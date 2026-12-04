"""Regression tests for corrupt-ledger fail-closed enforcement."""
import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from aaf.managed_record import ManagedRecordFirewall
from aaf.trusted import GateError


class AuditFailClosedTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = patch.dict(os.environ, {'COAI_DEMO_APPROVER_TOKEN': 'unit-test-token'})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.fw = ManagedRecordFirewall(os.path.join(self.tmp.name, 'unit.sqlite3'))

    def propose(self):
        record = self.fw.record()
        return self.fw.propose(record['record_id'], 'follow_up_status',
                               'scheduled', record['version'], 'audit integrity regression')

    def corrupt_hash(self):
        c = sqlite3.connect(self.fw.path)
        try:
            c.execute('UPDATE managed_events SET hash = ? WHERE seq = 1', ('0' * 64,))
            c.commit()
        finally: c.close()
        self.assertFalse(self.fw.verify()['valid'])

    def test_approve_rejects_corrupt_chain(self):
        action = self.propose()
        self.corrupt_hash()
        with self.assertRaisesRegex(GateError, 'audit integrity'):
            self.fw.approve(action['action_id'], action['contract_hash'], 'unit-test-token')
        self.assertEqual('pending_approval', self.fw.status(action['action_id'])['state'])

    def test_execute_rejects_corrupt_chain_without_side_effect(self):
        action = self.propose()
        self.fw.approve(action['action_id'], action['contract_hash'], 'unit-test-token')
        before = self.fw.record()
        self.corrupt_hash()
        with self.assertRaisesRegex(GateError, 'audit integrity'):
            self.fw.execute(action['action_id'], action['contract_hash'])
        self.assertEqual(before, self.fw.record())
        self.assertEqual('approved', self.fw.status(action['action_id'])['state'])
        c = sqlite3.connect(self.fw.path)
        try:
            effects = c.execute('SELECT COUNT(*) FROM managed_effects').fetchone()[0]
        finally: c.close()
        self.assertEqual(0, effects)

    def test_propose_rejects_corrupt_chain(self):
        self.propose()
        self.corrupt_hash()
        with self.assertRaisesRegex(GateError, 'audit integrity'):
            self.propose()
        c = sqlite3.connect(self.fw.path)
        try:
            count = c.execute('SELECT COUNT(*) FROM managed_actions').fetchone()[0]
        finally: c.close()
        self.assertEqual(1, count)

    def test_healthy_chain_allows_original_flow(self):
        action = self.propose()
        self.fw.approve(action['action_id'], action['contract_hash'], 'unit-test-token')
        receipt = self.fw.execute(action['action_id'], action['contract_hash'])
        self.assertEqual('sandbox_updated', receipt['status'])
        self.assertTrue(self.fw.verify()['valid'])


if __name__ == '__main__':
    unittest.main()
