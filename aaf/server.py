"""CoAi local-only demonstration HTTP server. Not for public deployment."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
import json
from aaf.engine import DemoEngine, ValidationError
from aaf.trusted import TrustedSlice, GateError
from aaf.managed_record import ManagedRecordFirewall

ENGINE=DemoEngine()
TRUSTED=None
MANAGED=None
def managed():
    global MANAGED
    if MANAGED is None:MANAGED=ManagedRecordFirewall()
    return MANAGED
def trusted():
    global TRUSTED
    if TRUSTED is None: TRUSTED=TrustedSlice()
    return TRUSTED
WEB_ROOT=(Path(__file__).resolve().parent.parent/'web').resolve()
STATIC_FILES={'/':'index.html','/static/app.js':'app.js','/static/style.css':'style.css'}
MIME={'html':'text/html; charset=utf-8','js':'text/javascript; charset=utf-8','css':'text/css; charset=utf-8'}

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,body):
        payload=json.dumps(body).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
    def static(self,path):
        name=STATIC_FILES.get(path)
        if name is None:return self.reply(404,{'error':'not_found'})
        payload=(WEB_ROOT/name).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type',MIME[name.rsplit('.',1)[-1]])
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path in STATIC_FILES:return self.static(path)
        if path=='/health':return self.reply(200,{'status':'ok','service':'coai-local','mode':'synthetic'})
        if path=='/managed/record':return self.reply(200,managed().record())
        if path=='/managed/audit/verify':return self.reply(200,managed().verify())
        if path.startswith('/managed/actions/'):
            try:return self.reply(200,managed().status(path.strip('/').split('/')[2]))
            except GateError as exc:return self.reply(404,{'error':str(exc)})
        if path=='/trusted/audit/verify':return self.reply(200,trusted().verify())
        if path.startswith('/trusted/actions/'):
            try:return self.reply(200,trusted().get(path.split('/')[3]))
            except GateError as exc:return self.reply(404,{'error':str(exc)})
        if path=='/audit/verify':return self.reply(200,{'valid':ENGINE.verify_chain(),'event_count':len(ENGINE.events)})
        if path=='/audit':
            with ENGINE.lock:
                return self.reply(200,{'events':json.loads(json.dumps(ENGINE.events))})
        if path.startswith('/requests/'):
            with ENGINE.lock:
                record=ENGINE.requests.get(path.split('/')[2])
                return self.reply(200,json.loads(json.dumps(record))) if record else self.reply(404,{'error':'not_found'})
        return self.reply(404,{'error':'not_found'})
    def do_POST(self):
        try:
            length=int(self.headers.get('Content-Length','0'))
            if length<1 or length>8192:raise ValidationError('invalid body length')
            body=json.loads(self.rfile.read(length))
            if not isinstance(body,dict):raise ValidationError('object required')
            path=urlsplit(self.path).path
            if path.startswith('/managed/actions/'):
                parts=path.strip('/').split('/')
                if len(parts)==4 and parts[:2]==['managed','actions'] and parts[3]=='approve':
                    token=self.headers.get('X-CoAi-Approval-Token')
                    return self.reply(200,managed().approve(parts[2],body.get('contract_hash'),token))
            if path.startswith('/trusted/actions/'):
                parts=path.strip('/').split('/')
                if len(parts)==4 and parts[:2]==['trusted','actions']:
                    token=self.headers.get('X-CoAi-Approval-Token')
                    if parts[3]=='approve':return self.reply(200,trusted().approve(parts[2],body.get('contract_hash'),token))
                    if parts[3]=='reject':return self.reply(200,trusted().reject(parts[2],token))
            if path=='/requests':return self.reply(201,ENGINE.create(body.get('owner'),body.get('pet'),body.get('observation'),self.headers.get('Idempotency-Key')))
            parts=path.strip('/').split('/')
            if len(parts)==3 and parts[0]=='requests':
                if parts[2]=='approve':return self.reply(200,ENGINE.approve(parts[1],body.get('actor')))
                if parts[2]=='reject':return self.reply(200,ENGINE.reject(parts[1],body.get('actor')))
            return self.reply(404,{'error':'not_found'})
        except (ValueError,TypeError,KeyError,ValidationError,GateError) as exc:return self.reply(400,{'error':str(exc)})

if __name__=='__main__':
    print('CoAi local demo: http://127.0.0.1:8765/')
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
