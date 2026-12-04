import unittest
import json
from threading import Thread
from urllib.request import urlopen, Request
from http.server import ThreadingHTTPServer
from aaf import server
from aaf.engine import DemoEngine

class Build04HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server.ENGINE=DemoEngine()
        cls.http=ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        cls.port=cls.http.server_address[1]
        cls.thread=Thread(target=cls.http.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown();cls.http.server_close();cls.thread.join()
    def request(self,path,body=None):
        data=json.dumps(body).encode() if body is not None else None
        with urlopen(Request(f'http://127.0.0.1:{self.port}{path}',data=data,headers={'Content-Type':'application/json'}),timeout=3) as r:
            return r.status,r.headers,r.read()
    def test_01_home_renders(self):
        status,headers,data=self.request('/')
        self.assertEqual(status,200)
        self.assertIn(b'CoAi',data)
        self.assertIn(b'Agent Studio',data)
        self.assertEqual(headers.get('X-Content-Type-Options'),'nosniff')
    def test_02_static_assets(self):
        for path in ('/static/app.js','/static/style.css'):
            code,_,data=self.request(path)
            self.assertEqual(code,200)
            self.assertGreater(len(data),500)
    def test_03_full_approval_flow(self):
        status,_,raw=self.request('/requests',{'owner':'demo','pet':'Pika','observation':'Skipped meal'})
        self.assertEqual(status,201)
        rid=json.loads(raw)['id']
        status,_,raw=self.request('/requests/'+rid+'/approve',{'actor':'demo'})
        self.assertEqual(status,200)
        payload=json.loads(raw)
        self.assertEqual(payload['state'],'completed')
        self.assertFalse(payload['tool_result']['external_effect'])
    def test_04_reject_flow(self):
        _,_,raw=self.request('/requests',{'owner':'demo','pet':'Pika','observation':'Unusual nap'})
        rid=json.loads(raw)['id']
        _,_,raw=self.request('/requests/'+rid+'/reject',{'actor':'demo'})
        self.assertEqual(json.loads(raw)['state'],'rejected')
    def test_05_audit_endpoint(self):
        _,_,raw=self.request('/audit')
        self.assertGreaterEqual(len(json.loads(raw)['events']),4)
        _,_,raw=self.request('/audit/verify')
        self.assertTrue(json.loads(raw)['valid'])
    def test_06_health_label(self):
        _,_,raw=self.request('/health')
        self.assertEqual(json.loads(raw)['service'],'coai-local')
    def test_07_ui_no_external_links(self):
        _,_,data=self.request('/')
        self.assertNotIn(b'https://',data)
if __name__=='__main__':unittest.main()
