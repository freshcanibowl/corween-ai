"""Actual localhost HTTP and SQLite audit timeline tests (not Kiro runtime proof)."""
import json, os, sqlite3, tempfile, threading, unittest
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from aaf.managed_record import ManagedRecordFirewall
from aaf.reviewer import ReviewerHandler

class TimelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=str(Path(self.tmp.name)/'audit.sqlite3')
        self.env=patch.dict(os.environ,{'COAI_TRUSTED_DB':self.db,'COAI_DEMO_APPROVER_TOKEN':'only-test-secret'})
        self.env.start()
        self.fw=ManagedRecordFirewall()
        self.server=ThreadingHTTPServer(('127.0.0.1',0),ReviewerHandler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join(timeout=3)
        self.env.stop();self.tmp.cleanup()
    def get(self,path,headers=None):
        return urlopen(Request(self.base+path,headers=headers or {}),timeout=4)
    def propose(self,reason='Synthetic audit timeline test'):
        return self.fw.propose('DEMO-CARE-001','follow_up_status','scheduled',1,reason)
    def test_empty_timeline_action(self):
        p=self.propose();t=self.fw.audit_timeline(p['action_id'])
        self.assertTrue(t['chain_valid']);self.assertEqual([e['kind'] for e in t['events']],['proposed'])
    def test_full_lifecycle_in_timeline(self):
        p=self.propose()
        self.fw.approve(p['action_id'],p['contract_hash'],'only-test-secret')
        self.fw.execute(p['action_id'],p['contract_hash'])
        t=self.fw.audit_timeline(p['action_id'])
        self.assertEqual([e['kind'] for e in t['events']],['proposed','approved','executed'])
        self.assertEqual(t['events_checked'],3)
        with self.get('/timeline?action_id='+p['action_id']) as resp:
            body=resp.read().decode('utf-8')
            self.assertIn('Approval Audit Timeline',body)
            self.assertIn('Ledger chain check:',body)
            self.assertNotIn('only-test-secret',body)
            self.assertEqual(resp.headers['Cache-Control'],'no-store')
    def test_per_action_filter_and_global_integrity(self):
        p=self.propose();q=self.propose('Another synthetic timeline test')
        t=self.fw.audit_timeline(p['action_id'])
        self.assertEqual(len(t['events']),1)
        self.assertEqual(t['events_checked'],2)
        c = sqlite3.connect(self.db)
        try:
            c.execute("UPDATE managed_events SET payload=? WHERE action_id=?",('{"tampered":true}',q['action_id']))
            c.commit()
        finally: c.close()
        damaged=self.fw.audit_timeline(p['action_id'])
        self.assertFalse(damaged['chain_valid']);self.assertEqual(damaged['events'],[])
        with self.assertRaises(HTTPError) as cm:self.get('/timeline?action_id='+p['action_id'])
        self.assertEqual(cm.exception.code,409)
    def test_escaped_untrusted_event_payload(self):
        p=self.propose('Synthetic <script>alert(1)</script> request')
        c = sqlite3.connect(self.db)
        try:
            # Do not modify the hash chain: proposal event only contains safe fields.
            pass
        finally: c.close()
        with self.get('/timeline?action_id='+p['action_id']) as resp:
            body=resp.read().decode('utf-8')
            self.assertNotIn('<script>',body)
        # Render a self-consistent event containing HTML, then ensure the UI escapes it.
        with self.fw._db() as c:
            c.execute('BEGIN IMMEDIATE')
            self.fw._event(c,p['action_id'],'synthetic_note',{'note':'<img src=x onerror=alert(1)>'})
            c.execute('COMMIT')
        with self.get('/timeline?action_id='+p['action_id']) as resp:
            body=resp.read().decode('utf-8')
            self.assertIn('&lt;img',body)
            self.assertNotIn('<img src=x',body)
    def test_unknown_action_and_bad_host(self):
        with self.assertRaises(HTTPError) as cm:self.get('/timeline?action_id=missing')
        self.assertEqual(cm.exception.code,404)
        p=self.propose()
        with self.assertRaises(HTTPError) as cm:self.get('/timeline?action_id='+p['action_id'],headers={'Host':'evil.test'})
        self.assertEqual(cm.exception.code,403)
    def test_invalid_ids_limits(self):
        p=self.propose()
        from aaf.trusted import GateError
        for value in ('',None,999,'x'*101):
            with self.assertRaises(GateError):self.fw.audit_timeline(value)
        for limit in (0,101,True):
            with self.assertRaises(GateError):self.fw.audit_timeline(p['action_id'],limit)
    def test_timeline_is_read_only(self):
        p=self.propose();before=self.fw.record()
        with self.get('/timeline?action_id='+p['action_id']) as resp:resp.read()
        self.assertEqual(before,self.fw.record())
        self.assertEqual(self.fw.status(p['action_id'])['state'],'pending_approval')
    def test_timeline_link_from_review(self):
        p=self.propose()
        with self.get('/review?action_id='+p['action_id']) as resp:
            self.assertIn('View approval audit timeline',resp.read().decode())
