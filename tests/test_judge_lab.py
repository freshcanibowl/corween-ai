"""CorWeen local Judge Lab: real HTTP + SQLite tests, NOT native Kiro evidence."""
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from aaf.reviewer import ReviewerHandler
from aaf.managed_record import ManagedRecordFirewall


class JudgeLabTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            'COAI_TRUSTED_DB': str(Path(self.tmp.name) / 'judge.db'),
            'COAI_DEMO_APPROVER_TOKEN': 'judge-unit-demo-token',
        })
        self.env.start()
        self.fw = ManagedRecordFirewall()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), ReviewerHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.env.stop()
        self.tmp.cleanup()

    def fetch(self, path, data=None, origin='same', headers=None):
        hdr = dict(headers or {})
        if data is not None:
            hdr['Content-Type'] = 'application/x-www-form-urlencoded'
            if origin == 'same':
                hdr['Origin'] = self.url
            elif origin is not None:
                hdr['Origin'] = origin
        req = Request(self.url + path,
                      data=urlencode(data).encode('utf8') if data is not None else None,
                      headers=hdr)
        try:
            with urlopen(req, timeout=4) as res:
                return res.status, res.read().decode()
        except HTTPError as e:
            return e.code, e.read().decode()

    def test_lab_renders_real_record_and_no_token(self):
        code, body = self.fetch('/lab')
        self.assertEqual(code, 200)
        self.assertIn('CorWeen AI', body)
        self.assertIn('DEMO-CARE-001', body)
        self.assertNotIn('judge-unit-demo-token', body)

    def test_full_judge_journey(self):
        code, body = self.fetch('/lab/propose', {'new_value':'scheduled', 'reason':'Synthetic daily follow-up demo'})
        self.assertEqual(code, 200)
        self.assertIn('NOT EXECUTED', body)
        queue = self.fw.review_queue()
        self.assertEqual(len(queue), 1)
        action = queue[0]
        aid, ah = action['action_id'], action['contract_hash']
        self.assertEqual(self.fw.record()['version'], 1)
        url = '/lab/execute'
        form = {'action_id':aid, 'contract_hash':ah}
        code, body = self.fetch(url, form)
        self.assertEqual(code, 409)
        self.assertIn('BLOCKED', body)
        self.assertEqual(self.fw.record()['version'], 1)
        code, _ = self.fetch('/approve', {'action_id':aid, 'contract_hash':ah,
                           'token':'judge-unit-demo-token', 'confirmation':'APPROVE EXACT ACTION'})
        self.assertEqual(code, 200)
        self.assertEqual(self.fw.record()['version'], 1)
        code, body = self.fetch(url, form)
        self.assertEqual(code, 200)
        self.assertIn('EXECUTED ONCE', body)
        self.assertEqual(self.fw.record()['version'], 2)
        code, body = self.fetch(url, form)
        self.assertEqual(code, 409)
        self.assertEqual(self.fw.record()['version'], 2)
        timeline = self.fw.audit_timeline(aid)
        self.assertEqual([e['kind'] for e in timeline['events']], ['proposed','approved','executed'])

    def test_invalid_proposal_is_denied(self):
        code, body = self.fetch('/lab/propose', {'new_value':'danger', 'reason':'Synthetic test invalid value'})
        self.assertEqual(code, 200)
        self.assertIn('DENY', body)
        self.assertEqual(self.fw.review_queue()[0]['state'], 'denied')
        self.assertEqual(self.fw.record()['version'], 1)

    def test_bad_origin_rejected(self):
        code, _ = self.fetch('/lab/propose', {'new_value':'scheduled','reason':'Synthetic example'},
                             origin='https://evil.invalid')
        self.assertEqual(code, 403)
        self.assertEqual(self.fw.review_queue(), [])

    def test_missing_origin_rejected(self):
        code, _ = self.fetch('/lab/propose', {'new_value':'scheduled','reason':'Synthetic example'},origin=None)
        self.assertEqual(code, 403)
        self.assertEqual(self.fw.review_queue(), [])

    def test_html_in_proposal_reason_escaped_in_review(self):
        self.fetch('/lab/propose', {'new_value':'scheduled', 'reason':'Synthetic <script>alert(1)</script> incident'})
        aid = self.fw.review_queue()[0]['action_id']
        code, body = self.fetch('/review?action_id='+aid)
        self.assertEqual(code, 200)
        self.assertNotIn('<script>',body)
        self.assertIn('&lt;script&gt;',body)

    def test_invalid_execution_binding_rejected(self):
        code, _ = self.fetch('/lab/execute', {'action_id':'missing', 'contract_hash':'ABC'})
        self.assertEqual(code,400)
        self.assertEqual(self.fw.record()['version'],1)

    def test_lab_not_public_host(self):
        code, _ = self.fetch('/lab', headers={'Host':'evil.invalid'})
        self.assertEqual(code,403)
