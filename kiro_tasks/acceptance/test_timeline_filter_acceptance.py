"""Red-first contract for the genuine Kiro native implementation sprint.

Intentionally OUTSIDE tests/: baseline remains green until Kiro implements it.
Execute: python -m unittest discover -s kiro_tasks/acceptance -p 'test_*.py' -v
Expected BEFORE Kiro: failures (RED). Do not rewrite tests to achieve a pass.
"""
import os
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from aaf.managed_record import ManagedRecordFirewall
from aaf.reviewer import ReviewerHandler

class NativeKiroTimelineFilterAcceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            'COAI_TRUSTED_DB': str(Path(self.temp.name) / 'native-acceptance.sqlite3'),
            'COAI_DEMO_APPROVER_TOKEN': 'test-only-not-a-real-identity'
        })
        self.env.start()
        self.firewall = ManagedRecordFirewall()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), ReviewerHandler)
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'
        self.proposal = self.firewall.propose('DEMO-CARE-001', 'follow_up_status',
            'scheduled', 1, 'Kiro synthetic acceptance test')
        self.action = self.proposal['action_id']
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join(timeout=3)
        self.env.stop()
        self.temp.cleanup()
    def page(self, kind=None):
        params = {'action_id': self.action}
        if kind is not None: params['kind'] = kind
        return urlopen(self.base+'/timeline?'+urlencode(params), timeout=5)
    def test_proposed_filter_only_proposal_event(self):
        with self.page('proposed') as response:
            body = response.read().decode()
        self.assertIn('proposed', body)
        self.assertNotIn('<h3>approved · event', body)
        self.assertIn('kind=proposed', body, 'Selected filter must remain in the page navigation')
    def test_approved_filter_omits_proposed_event(self):
        self.firewall.approve(self.action,self.proposal['contract_hash'],'test-only-not-a-real-identity')
        with self.page('approved') as response:
            body = response.read().decode()
        self.assertIn('<h3>approved · event', body)
        self.assertNotIn('<h3>proposed · event', body)
    def test_executed_filter_omits_other_events(self):
        self.firewall.approve(self.action,self.proposal['contract_hash'],'test-only-not-a-real-identity')
        self.firewall.execute(self.action,self.proposal['contract_hash'])
        with self.page('executed') as response:
            body = response.read().decode()
        self.assertIn('<h3>executed · event', body)
        self.assertNotIn('<h3>proposed · event', body)
        self.assertNotIn('<h3>approved · event', body)
    def test_empty_approved_filter_has_accessible_message(self):
        with self.page('approved') as response:
            body = response.read().decode().lower()
        self.assertIn('no matching events', body)
    def test_unknown_filter_is_http_400(self):
        with self.assertRaises(HTTPError) as raised:
            self.page('DROP TABLE events')
        self.assertEqual(raised.exception.code,400)
    def test_duplicated_filter_is_http_400(self):
        params = urlencode({'action_id':self.action}) + '&kind=approved&kind=executed'
        with self.assertRaises(HTTPError) as raised:
            urlopen(self.base+'/timeline?'+params, timeout=5)
        self.assertEqual(raised.exception.code,400)
    def test_default_without_filter_still_shows_all_events(self):
        self.firewall.approve(self.action,self.proposal['contract_hash'],'test-only-not-a-real-identity')
        with self.page() as response:
            body = response.read().decode()
        self.assertIn('<h3>proposed · event', body)
        self.assertIn('<h3>approved · event', body)
    def test_filter_must_validate_full_chain_before_selection(self):
        import sqlite3
        another = self.firewall.propose('DEMO-CARE-001','follow_up_status',
            'closed',1,'Second synthetic action')
        db = sqlite3.connect(os.environ['COAI_TRUSTED_DB'])
        try:
            db.execute('UPDATE managed_events SET payload=? WHERE action_id=?',
                ('{"tamper":true}',another['action_id']))
            db.commit()
        finally:
            db.close()
        with self.assertRaises(HTTPError) as raised:
            self.page('proposed')
        self.assertEqual(raised.exception.code,409)

if __name__=='__main__': unittest.main()
