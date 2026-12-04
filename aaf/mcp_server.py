"""Minimal MCP JSON-RPC stdio server: synthetic, read-only tool calls only.
Deliberately no network, credentials, or external actions. stdout is protocol-only.
"""
import json
import sys
from aaf.engine import DemoEngine, ValidationError
from aaf.trusted import TrustedSlice, GateError
from aaf.managed_record import ManagedRecordFirewall

ENGINE = DemoEngine()
TRUSTED = None
MANAGED = None
def managed():
    global MANAGED
    if MANAGED is None: MANAGED=ManagedRecordFirewall()
    return MANAGED
def trusted():
    global TRUSTED
    if TRUSTED is None: TRUSTED = TrustedSlice()
    return TRUSTED
TOOLS = [
  {"name":"coai_propose_record_change","description":"Propose a synthetic managed-record change; requires human approval, never external execution","inputSchema":{"type":"object","properties":{"record_id":{"type":"string"},"field":{"type":"string"},"new_value":{"type":"string"},"expected_version":{"type":"integer"},"reason":{"type":"string"}},"required":["record_id","field","new_value","expected_version","reason"],"additionalProperties":False}},
  {"name":"coai_execute_record_change","description":"Execute an approved, hash-bound managed-record update IN LOCAL SANDBOX ONLY","inputSchema":{"type":"object","properties":{"action_id":{"type":"string"},"contract_hash":{"type":"string"}},"required":["action_id","contract_hash"],"additionalProperties":False}},
  {"name":"coai_get_record_change","description":"Retrieve state of proposed synthetic change","inputSchema":{"type":"object","properties":{"action_id":{"type":"string"}},"required":["action_id"],"additionalProperties":False}},
  {"name":"coai_verify_record_audit","description":"Check local managed record event hash-chain; not immutable","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
  {"name":"coai_preview_care_action", "description":"Preview a synthetic pet-care recommendation; no execution or external effects", "inputSchema":{"type":"object","properties":{"pet":{"type":"string","maxLength":100},"observation":{"type":"string","maxLength":500}},"required":["pet","observation"],"additionalProperties":False}},
  {"name":"coai_verify_demo_audit", "description":"Verify integrity of in-memory synthetic audit chain", "inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
  {"name":"coai_propose_trusted_action", "description":"Create a synthetic action contract in shared local SQLite; execution requires separate human approval via localhost HTTP", "inputSchema":{"type":"object","properties":{"pet":{"type":"string"},"observation":{"type":"string"},"risk":{"enum":["low","high"]}},"required":["pet","observation"],"additionalProperties":False}},
  {"name":"coai_get_trusted_action", "description":"Read shared local synthetic action state", "inputSchema":{"type":"object","properties":{"action_id":{"type":"string"}},"required":["action_id"],"additionalProperties":False}},
  {"name":"coai_execute_approved_action", "description":"Execute an already-approved exact action in local sandbox only (no external effects)", "inputSchema":{"type":"object","properties":{"action_id":{"type":"string"},"contract_hash":{"type":"string"}},"required":["action_id","contract_hash"],"additionalProperties":False}},
  {"name":"coai_verify_trusted_audit", "description":"Check local SQLite event hash-chain consistency (not immutable)", "inputSchema":{"type":"object","properties":{},"additionalProperties":False}}
]
def result(content, error=False):
    return {"content":[{"type":"text","text":json.dumps(content, sort_keys=True)}],"isError":error}

def handle(obj):
    if not isinstance(obj, dict) or obj.get('jsonrpc') != '2.0':
        return {"jsonrpc":"2.0", "id": obj.get('id') if isinstance(obj,dict) else None,"error":{"code":-32600,"message":"Invalid Request"}}
    if 'id' not in obj: return None  # client notifications need no response
    ident=obj['id'];method=obj.get('method');params=obj.get('params') or {}
    base={"jsonrpc":"2.0","id":ident}
    if method=='initialize':
        base['result']={"protocolVersion":"2025-06-18","capabilities":{"tools":{"listChanged":False}},"serverInfo":{"name":"coai-synthetic-readonly","version":"0.5.0"}}
    elif method=='ping':base['result']={}
    elif method=='tools/list':base['result']={"tools":TOOLS}
    elif method=='tools/call':
        name=params.get('name') if isinstance(params,dict) else None
        args=params.get('arguments',{}) if isinstance(params,dict) else {}
        if not isinstance(args,dict):
            base['result']=result({"error":"arguments must be an object"},True)
        elif name=='coai_preview_care_action':
            pet=args.get('pet');obs=args.get('observation')
            if set(args)-{'pet','observation'} or not all(isinstance(v,str) and 0<len(v.strip())<=limit for v,limit in [(pet,100),(obs,500)]):
                base['result']=result({"error":"invalid synthetic input"},True)
            else:
                base['result']=result({"pet":pet,"suggestion":"Record the next meal; contact a veterinarian if concerned.","mode":"synthetic_preview","external_effect":False,"approval_required_for_action":True})
        elif name=='coai_verify_demo_audit':
            if args:base['result']=result({"error":"no arguments expected"},True)
            else:base['result']=result({"valid":ENGINE.verify_chain(),"events":len(ENGINE.events),"mode":"in_memory_demo"})
        elif name in ('coai_propose_record_change','coai_execute_record_change','coai_get_record_change','coai_verify_record_audit'):
            allowed={'coai_propose_record_change':{'record_id','field','new_value','expected_version','reason'},
                'coai_execute_record_change':{'action_id','contract_hash'},
                'coai_get_record_change':{'action_id'},'coai_verify_record_audit':set()}
            if set(args)-allowed[name]:base['result']=result({'error':'unexpected fields'},True)
            else:
                try:
                    if name=='coai_propose_record_change':
                        output=managed().propose(args.get('record_id'),args.get('field'),args.get('new_value'),args.get('expected_version'),args.get('reason'))
                    elif name=='coai_execute_record_change':output=managed().execute(args.get('action_id'),args.get('contract_hash'))
                    elif name=='coai_get_record_change':output=managed().status(args.get('action_id'))
                    else:output=managed().verify()
                    base['result']=result(output)
                except (GateError,ValueError,TypeError,KeyError) as exc:base['result']=result({'error':str(exc)},True)
        elif name in ('coai_propose_trusted_action','coai_get_trusted_action','coai_execute_approved_action','coai_verify_trusted_audit'):
            allowed = {
              'coai_propose_trusted_action':{'pet','observation','risk'},
              'coai_get_trusted_action':{'action_id'},
              'coai_execute_approved_action':{'action_id','contract_hash'},
              'coai_verify_trusted_audit':set(),
            }
            if set(args)-allowed[name]:base['result']=result({'error':'unexpected fields'},True)
            else:
                try:
                    if name=='coai_propose_trusted_action':out=trusted().propose(args.get('pet'),args.get('observation'),args.get('risk','high'))
                    elif name=='coai_get_trusted_action':out=trusted().get(args.get('action_id'))
                    elif name=='coai_execute_approved_action':out=trusted().execute(args.get('action_id'),args.get('contract_hash'))
                    else:out=trusted().verify()
                    base['result']=result(out)
                except (GateError,ValueError,TypeError,KeyError) as exc:
                    base['result']=result({'error':str(exc)},True)
        else:base['result']=result({'error':'tool not found'},True)
    else:base['error']={"code":-32601,"message":"Method not found"}
    return base

def main():
    # JSON-RPC 2.0 line-delimited stdio transport; protocol messages only on stdout.
    for line in sys.stdin:
        if not line.strip():continue
        try:
            request=json.loads(line)
            response=handle(request)
        except (ValueError,TypeError):
            response={"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"Parse error"}}
        if response is not None:
            sys.stdout.write(json.dumps(response,separators=(',',':'))+'\n')
            sys.stdout.flush()
if __name__=='__main__':main()
