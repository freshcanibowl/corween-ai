"""P0 regression: negative authorization, binding, replay, expiry, persistence and process boundary."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from unittest.mock import patch

from aaf.trusted import TrustedSlice, GateError
from aaf.server import Handler

ROOT=Path(__file__).resolve().parents[1]

class TrustedTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=str(Path(self.tmp.name)/'trusted.sqlite3')
        self.now=[1000.]
        self.engine=TrustedSlice(self.path,clock=lambda:self.now[0])
        self.env=patch.dict(os.environ,{'COAI_DEMO_APPROVER_TOKEN':'synthetic-secret-123','COAI_TRUSTED_DB':self.path})
        self.env.start()
    def tearDown(self):
        self.env.stop();self.tmp.cleanup()
    def proposal(self):
        return self.engine.propose('Pika','synthetic ate half breakfast')
    def test_proposal_and_policy(self):
        a=self.proposal();self.assertEqual(a['state'],'pending_approval');self.assertFalse(a['external_effect']);self.assertEqual(a['contract']['tool'],'sandbox.record_observation')
    def test_no_approval_execute_is_denied(self):
        a=self.proposal()
        with self.assertRaises(GateError):self.engine.execute(a['id'],a['contract_hash'])
    def test_wrong_token(self):
        a=self.proposal()
        with self.assertRaises(GateError):self.engine.approve(a['id'],a['contract_hash'],'wrong')
    def test_missing_token(self):
        a=self.proposal()
        with patch.dict(os.environ,{'COAI_DEMO_APPROVER_TOKEN':''}):
            with self.assertRaises(GateError):self.engine.approve(a['id'],a['contract_hash'],'')
    def test_tampered_approval_digest(self):
        a=self.proposal()
        with self.assertRaises(GateError):self.engine.approve(a['id'],'0'*64,'synthetic-secret-123')
    def test_approve_execute_and_no_replay(self):
        a=self.proposal()
        self.engine.approve(a['id'],a['contract_hash'],'synthetic-secret-123')
        out=self.engine.execute(a['id'],a['contract_hash'])
        self.assertFalse(out['external_effect']);self.assertEqual(self.engine.get(a['id'])['state'],'completed')
        with self.assertRaises(GateError):self.engine.execute(a['id'],a['contract_hash'])
    def test_wrong_payload_digest_execute(self):
        a=self.proposal();self.engine.approve(a['id'],a['contract_hash'],'synthetic-secret-123')
        with self.assertRaises(GateError):self.engine.execute(a['id'],'1'*64)
    def test_expired_before_approval(self):
        a=self.engine.propose('Pika','food',ttl_seconds=2);self.now[0]+=3
        with self.assertRaises(GateError):self.engine.approve(a['id'],a['contract_hash'],'synthetic-secret-123')
    def test_expired_after_approval(self):
        a=self.engine.propose('Pika','food',ttl_seconds=2)
        self.engine.approve(a['id'],a['contract_hash'],'synthetic-secret-123');self.now[0]+=3
        with self.assertRaises(GateError):self.engine.execute(a['id'],a['contract_hash'])
    def test_reject_deny(self):
        a=self.proposal();self.engine.reject(a['id'],'synthetic-secret-123')
        with self.assertRaises(GateError):self.engine.execute(a['id'],a['contract_hash'])
    def test_unknown_tool_denied_and_contract_corruption(self):
        a=self.proposal();self.engine.approve(a['id'],a['contract_hash'],'synthetic-secret-123')
        with self.engine._db() as con:
            obj=json.loads(con.execute('SELECT contract FROM actions WHERE id=?',(a['id'],)).fetchone()['contract'])
            obj['tool']='dangerous.external.call'
            con.execute('UPDATE actions SET contract=? WHERE id=?',(json.dumps(obj),a['id']))
        with self.assertRaises(GateError):self.engine.execute(a['id'],a['contract_hash'])
    def test_persistence_and_audit_tamper_detection(self):
        a=self.proposal();fresh=TrustedSlice(self.path,clock=lambda:self.now[0]);self.assertEqual(fresh.get(a['id'])['state'],'pending_approval')
        self.assertTrue(fresh.verify()['valid'])
        with self.engine._db() as con:con.execute('UPDATE events SET kind=? WHERE seq=1',('spoofed',))
        self.assertFalse(fresh.verify()['valid'])
    def test_concurrent_execution_exactly_once(self):
        a=self.proposal();self.engine.approve(a['id'],a['contract_hash'],'synthetic-secret-123')
        outputs=[]
        def run():
            try:outputs.append(self.engine.execute(a['id'],a['contract_hash']))
            except GateError:outputs.append('rejected')
        ts=[threading.Thread(target=run) for _ in range(8)]
        for t in ts:t.start()
        for t in ts:t.join()
        self.assertEqual(sum(isinstance(x,dict) for x in outputs),1)
    def test_invalid_input_and_policy(self):
        with self.assertRaises(GateError):self.engine.propose('Pika','observation',risk='unsafe')
        with self.assertRaises(GateError):self.engine.propose('Pika','',risk='high')

    def test_cross_process_mcp_http_approval_and_execute(self):
        """Actual subprocess MCP proposes -> separate HTTP server approves -> same MCP executes."""
        import aaf.server as srv
        srv.TRUSTED=TrustedSlice(self.path)
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        proc=subprocess.Popen([sys.executable,'-m','aaf.mcp_server'],cwd=str(ROOT),env=os.environ.copy(),
             stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf8')
        try:
            counter=[0]
            def call(method,params=None):
                counter[0]+=1
                req={'jsonrpc':'2.0','id':counter[0],'method':method,'params':params or {}}
                proc.stdin.write(json.dumps(req)+'\n');proc.stdin.flush()
                r=json.loads(proc.stdout.readline());self.assertEqual(r['id'],counter[0]);return r['result']
            def tool(name, args):
                response=call('tools/call',{'name':name,'arguments':args})
                return json.loads(response['content'][0]['text']),response['isError']
            call('initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'p0-test','version':'1.0'}})
            action,err=tool('coai_propose_trusted_action',{'pet':'Pika','observation':'synthetic sample'});self.assertFalse(err)
            blocked,err=tool('coai_execute_approved_action',{'action_id':action['id'],'contract_hash':action['contract_hash']});self.assertTrue(err)
            url=f"http://127.0.0.1:{server.server_port}/trusted/actions/{action['id']}/approve"
            body=json.dumps({'contract_hash':action['contract_hash']}).encode()
            with self.assertRaises(HTTPError) as ctx:urlopen(Request(url,data=body,headers={'Content-Type':'application/json','X-CoAi-Approval-Token':'wrong'}),timeout=5)
            self.assertEqual(ctx.exception.code,400)
            with urlopen(Request(url,data=body,headers={'Content-Type':'application/json','X-CoAi-Approval-Token':'synthetic-secret-123'}),timeout=5) as resp:
                self.assertEqual(json.load(resp)['state'],'approved')
            receipt,err=tool('coai_execute_approved_action',{'action_id':action['id'],'contract_hash':action['contract_hash']})
            self.assertFalse(err);self.assertFalse(receipt['external_effect'])
            replay,err=tool('coai_execute_approved_action',{'action_id':action['id'],'contract_hash':action['contract_hash']});self.assertTrue(err)
            status,err=tool('coai_get_trusted_action',{'action_id':action['id']});self.assertEqual(status['state'],'completed')
            audit,err=tool('coai_verify_trusted_audit',{});self.assertTrue(audit['valid']);self.assertEqual(audit['events_checked'],3)
        finally:
            proc.stdin.close();proc.wait(timeout=5);proc.stdout.close();proc.stderr.close()
            server.shutdown();server.server_close();thread.join(timeout=5);srv.TRUSTED=None
