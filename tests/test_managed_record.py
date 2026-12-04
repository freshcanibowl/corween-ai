"""Security-oriented regression. Not an external pentest or identity authentication proof."""
import json, os, subprocess, sys, tempfile, threading, unittest
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from aaf.managed_record import ManagedRecordFirewall
from aaf.trusted import GateError
from aaf.server import Handler

ROOT=Path(__file__).resolve().parents[1]
TOKEN='synthetic-only-reviewer-token'
class ManagedRecordTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.db=str(Path(self.temp.name)/'demo.db')
        self.clock=[1000.0]
        self.patch=patch.dict(os.environ,{'COAI_TRUSTED_DB':self.db,'COAI_DEMO_APPROVER_TOKEN':TOKEN})
        self.patch.start()
        self.fw=ManagedRecordFirewall(self.db,clock=lambda:self.clock[0])
    def tearDown(self):self.patch.stop();self.temp.cleanup()
    def propose(self,**kwargs):return self.fw.propose('DEMO-CARE-001','follow_up_status',kwargs.pop('value','scheduled'),kwargs.pop('version',1),kwargs.pop('reason','Synthetic case requires follow-up'),**kwargs)
    def test_policy_requires_approval(self):
        p=self.propose();self.assertEqual(p['policy']['decision'],'REQUIRE_APPROVAL');self.assertEqual(p['state'],'pending_approval')
    def test_unapproved_execution_denied_without_mutation(self):
        p=self.propose()
        with self.assertRaises(GateError):self.fw.execute(p['action_id'],p['contract_hash'])
        self.assertEqual(self.fw.record()['version'],1)
    def test_wrong_reviewer_credential_denied(self):
        p=self.propose()
        with self.assertRaises(GateError):self.fw.approve(p['action_id'],p['contract_hash'],'wrong')
    def test_approval_hash_mismatch_denied(self):
        p=self.propose()
        with self.assertRaises(GateError):self.fw.approve(p['action_id'],'f'*64,TOKEN)
    def test_unapproved_tool_denied(self):
        p=self.propose(tool='production.modify_record');self.assertEqual(p['policy']['decision'],'DENY')
        with self.assertRaises(GateError):self.fw.approve(p['action_id'],p['contract_hash'],TOKEN)
    def test_unapproved_field_denied(self):
        p=self.fw.propose('DEMO-CARE-001','bank_account','1234',1,'Change payment record');self.assertEqual(p['policy']['decision'],'DENY')
    def test_unknown_record_denied(self):
        p=self.fw.propose('PRODUCTION-001','follow_up_status','closed',1,'Synthetic demo requested');self.assertEqual(p['policy']['decision'],'DENY')
    def test_stale_proposal_denied(self):
        p=self.propose(version=2);self.assertEqual(p['policy']['decision'],'DENY')
    def test_denies_missing_reason(self):
        p=self.propose(reason='x');self.assertEqual(p['policy']['decision'],'DENY')
    def test_valid_approval_exactly_once_with_receipt(self):
        p=self.propose();a=self.fw.approve(p['action_id'],p['contract_hash'],TOKEN)
        self.assertEqual(a['approved_hash'],p['contract_hash'])
        r=self.fw.execute(p['action_id'],p['contract_hash'])
        self.assertFalse(r['external_effect']);self.assertEqual(r['after']['version'],2)
        self.assertEqual(r['before']['follow_up_status'],'needs_review')
        self.assertEqual(self.fw.record()['status'],'scheduled')
        self.assertEqual(self.fw.status(p['action_id'])['receipt']['receipt_id'],r['receipt_id'])
        with self.assertRaises(GateError):self.fw.execute(p['action_id'],p['contract_hash'])
        self.assertEqual(self.fw.record()['version'],2)
    def test_execute_payload_change_denied(self):
        p=self.propose();self.fw.approve(p['action_id'],p['contract_hash'],TOKEN)
        with self.assertRaises(GateError):self.fw.execute(p['action_id'],'0'*64)
    def test_database_contract_tamper_denied(self):
        p=self.propose();self.fw.approve(p['action_id'],p['contract_hash'],TOKEN)
        with self.fw._db() as c:
            contract=json.loads(c.execute('SELECT contract FROM managed_actions WHERE action_id=?',(p['action_id'],)).fetchone()['contract'])
            contract['new_value']='closed'
            c.execute('UPDATE managed_actions SET contract=? WHERE action_id=?',(json.dumps(contract),p['action_id']))
        with self.assertRaises(GateError):self.fw.execute(p['action_id'],p['contract_hash'])
    def test_expired_approval_denied(self):
        p=self.propose(ttl_seconds=2);self.fw.approve(p['action_id'],p['contract_hash'],TOKEN);self.clock[0]+=3
        with self.assertRaises(GateError):self.fw.execute(p['action_id'],p['contract_hash'])
    def test_stale_version_between_propose_and_execute(self):
        p1=self.propose();p2=self.propose(value='closed')
        self.fw.approve(p1['action_id'],p1['contract_hash'],TOKEN)
        self.fw.approve(p2['action_id'],p2['contract_hash'],TOKEN)
        self.fw.execute(p1['action_id'],p1['contract_hash'])
        with self.assertRaises(GateError):self.fw.execute(p2['action_id'],p2['contract_hash'])
    def test_concurrency_one_effect(self):
        p=self.propose();self.fw.approve(p['action_id'],p['contract_hash'],TOKEN)
        results=[]
        def task():
            try:results.append(self.fw.execute(p['action_id'],p['contract_hash']))
            except GateError:results.append('denied')
        threads=[threading.Thread(target=task) for _ in range(6)]
        for t in threads:t.start()
        for t in threads:t.join()
        self.assertEqual(sum(isinstance(i,dict) for i in results),1)
    def test_audit_detects_modification(self):
        p=self.propose();self.assertTrue(self.fw.verify()['valid'])
        with self.fw._db() as c:c.execute("UPDATE managed_events SET kind='rewritten' WHERE seq=1")
        self.assertFalse(self.fw.verify()['valid'])
    def test_cross_process_mcp_http_record_update(self):
        import aaf.server as servermod
        servermod.MANAGED=ManagedRecordFirewall(self.db)
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        proc=subprocess.Popen([sys.executable,'-m','aaf.mcp_server'],cwd=str(ROOT),env=os.environ.copy(),
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
        try:
            ix=[0]
            def rpc(method,params):
                ix[0]+=1;proc.stdin.write(json.dumps({'jsonrpc':'2.0','id':ix[0],'method':method,'params':params})+'\n');proc.stdin.flush()
                o=json.loads(proc.stdout.readline());self.assertEqual(o['id'],ix[0]);return o['result']
            def tool(name,args):
                o=rpc('tools/call',{'name':name,'arguments':args});return json.loads(o['content'][0]['text']),o['isError']
            rpc('initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'test','version':'1'}})
            p,err=tool('coai_propose_record_change',{'record_id':'DEMO-CARE-001','field':'follow_up_status','new_value':'scheduled','expected_version':1,'reason':'Synthetic alert needs human follow-up'})
            self.assertFalse(err)
            denied,err=tool('coai_execute_record_change',{'action_id':p['action_id'],'contract_hash':p['contract_hash']});self.assertTrue(err)
            url='http://127.0.0.1:%s/managed/actions/%s/approve'%(server.server_port,p['action_id'])
            request=Request(url,data=json.dumps({'contract_hash':p['contract_hash']}).encode(),headers={'Content-Type':'application/json','X-CoAi-Approval-Token':TOKEN})
            with urlopen(request,timeout=4) as reply:self.assertEqual(json.load(reply)['state'],'approved')
            receipt,err=tool('coai_execute_record_change',{'action_id':p['action_id'],'contract_hash':p['contract_hash']})
            self.assertFalse(err);self.assertFalse(receipt['external_effect'])
            with urlopen('http://127.0.0.1:%s/managed/record'%server.server_port,timeout=4) as reply:self.assertEqual(json.load(reply)['version'],2)
            blocked,err=tool('coai_execute_record_change',{'action_id':p['action_id'],'contract_hash':p['contract_hash']});self.assertTrue(err)
            audit,err=tool('coai_verify_record_audit',{});self.assertFalse(err);self.assertTrue(audit['valid'])
        finally:
            proc.stdin.close();proc.wait(timeout=5);proc.stdout.close();proc.stderr.close()
            server.shutdown();server.server_close();thread.join(timeout=5);servermod.MANAGED=None
