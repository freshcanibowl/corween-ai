import json, subprocess, sys, unittest
from aaf.mcp_server import handle

class TestMCP(unittest.TestCase):
    def rpc(self,method,params=None):
        return handle({"jsonrpc":"2.0","id":1,"method":method,"params":params or {}})
    def test_initialize(self):
        x=self.rpc('initialize')['result'];self.assertEqual(x['protocolVersion'],'2025-06-18')
    def test_ping(self):self.assertEqual(self.rpc('ping')['result'],{})
    def test_tools(self):
        names=[x['name'] for x in self.rpc('tools/list')['result']['tools']]
        self.assertTrue({'coai_preview_care_action','coai_verify_demo_audit'} <= set(names))
    def test_preview(self):
        r=self.rpc('tools/call',{'name':'coai_preview_care_action','arguments':{'pet':'Pika','observation':'Ate half meal'}})['result']
        self.assertFalse(json.loads(r['content'][0]['text'])['external_effect'])
    def test_invalid_preview(self):
        r=self.rpc('tools/call',{'name':'coai_preview_care_action','arguments':{'pet':'Pika','observation':' '}})['result']
        self.assertTrue(r['isError'])
    def test_unknown_tool(self):
        r=self.rpc('tools/call',{'name':'dangerous.execute','arguments':{}})['result'];self.assertTrue(r['isError'])
    def test_audit(self):
        r=self.rpc('tools/call',{'name':'coai_verify_demo_audit','arguments':{}})['result']
        self.assertTrue(json.loads(r['content'][0]['text'])['valid'])
    def test_notification(self):
        self.assertIsNone(handle({'jsonrpc':'2.0','method':'notifications/initialized'}))
    def test_unknown_method(self):self.assertEqual(self.rpc('bad')['error']['code'],-32601)
    def test_stdio_subprocess(self):
        reqs=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'test','version':'1'}}}, {'jsonrpc':'2.0','method':'notifications/initialized'}, {'jsonrpc':'2.0','id':2,'method':'tools/list'}, {'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':'coai_preview_care_action','arguments':{'pet':'Pika','observation':'Synthetic'}}}]
        p=subprocess.run([sys.executable,'-m','aaf.mcp_server'],input=''.join(json.dumps(x)+'\n' for x in reqs),text=True,capture_output=True,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr)
        lines=[json.loads(x) for x in p.stdout.splitlines()]
        self.assertEqual(len(lines),3);self.assertEqual([x['id'] for x in lines],[1,2,3])
