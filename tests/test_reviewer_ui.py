"""Real localhost HTTP review UI tests: not Kiro runtime evidence."""
import os, tempfile, threading, unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
from aaf.reviewer import ReviewerHandler
from aaf.managed_record import ManagedRecordFirewall

class ReviewerUITests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'COAI_TRUSTED_DB':str(Path(self.t.name)/'db.sqlite'),'COAI_DEMO_APPROVER_TOKEN':'test-local-secret'})
        self.env.start()
        self.fw=ManagedRecordFirewall()
        self.srv=ThreadingHTTPServer(('127.0.0.1',0),ReviewerHandler)
        self.thread=threading.Thread(target=self.srv.serve_forever,daemon=True);self.thread.start()
        self.url=f'http://127.0.0.1:{self.srv.server_port}'
    def tearDown(self):
        self.srv.shutdown();self.srv.server_close();self.thread.join(timeout=3);self.env.stop();self.t.cleanup()
    def get(self,path='/',headers=None):
        return urlopen(Request(self.url+path,headers=headers or {}),timeout=3)
    def post(self,p,origin=None,headers=None):
        h={'Content-Type':'application/x-www-form-urlencoded','Origin':origin or self.url}
        h.update(headers or {})
        req=Request(self.url+'/approve',data=urlencode(p).encode(),headers=h,method='POST')
        try:return urlopen(req,timeout=3).status
        except HTTPError as e:return e.code
    def proposal(self):return self.fw.propose('DEMO-CARE-001','follow_up_status','scheduled',1,'A synthetic follow-up case')
    def form(self,p,token='test-local-secret',confirm='APPROVE EXACT ACTION'):
        return {'action_id':p['action_id'],'contract_hash':p['contract_hash'],'token':token,'confirmation':confirm}
    def test_queue_and_review_details(self):
        p=self.proposal()
        with self.get('/') as r:
            body=r.read().decode();self.assertIn(p['action_id'],body);self.assertEqual(r.headers['Cache-Control'],'no-store')
        with self.get('/review?action_id='+p['action_id']) as r:
            body=r.read().decode();self.assertIn('DEMO-CARE-001',body);self.assertIn(p['contract_hash'],body)
            self.assertIn('modifying a managed record requires human review',body)
            self.assertNotIn('test-local-secret',body)
    def test_approval_does_not_execute(self):
        p=self.proposal();self.assertEqual(self.post(self.form(p)),200)
        self.assertEqual(self.fw.status(p['action_id'])['state'],'approved')
        self.assertEqual(self.fw.record()['version'],1)
        receipt=self.fw.execute(p['action_id'],p['contract_hash']);self.assertFalse(receipt['external_effect'])
    def test_wrong_token_rejected(self):
        p=self.proposal();self.assertEqual(self.post(self.form(p,token='incorrect')),400)
        self.assertEqual(self.fw.status(p['action_id'])['state'],'pending_approval')
    def test_incorrect_digest_rejected(self):
        p=self.proposal();f=self.form(p);f['contract_hash']='0'*64;self.assertEqual(self.post(f),400)
    def test_confirmation_required(self):
        p=self.proposal();self.assertEqual(self.post(self.form(p,confirm='yes')),400)
    def test_cross_site_origin_rejected(self):
        p=self.proposal();self.assertEqual(self.post(self.form(p),origin='http://evil.example'),403)
    def test_missing_origin_rejected(self):
        p=self.proposal();self.assertEqual(self.post(self.form(p),headers={'Origin':'null'}),403)
    def test_host_header_rejected(self):
        with self.assertRaises(HTTPError) as ctx:self.get('/',headers={'Host':'evil.example'})
        self.assertEqual(ctx.exception.code,403)
    def test_no_approval_form_after_approval(self):
        p=self.proposal();self.assertEqual(self.post(self.form(p)),200)
        with self.get('/review?action_id='+p['action_id']) as r:
            self.assertNotIn('type="password"',r.read().decode())
    def test_unknown_action_404(self):
        with self.assertRaises(HTTPError) as ctx:self.get('/review?action_id=missing')
        self.assertEqual(ctx.exception.code,404)
    def test_html_escape_contract_reason(self):
        p=self.fw.propose('DEMO-CARE-001','follow_up_status','scheduled',1,'Synthetic <script>alert(1)</script> comment')
        with self.get('/review?action_id='+p['action_id']) as r:
            body=r.read().decode();self.assertNotIn('<script>',body);self.assertIn('&lt;script&gt;',body)
