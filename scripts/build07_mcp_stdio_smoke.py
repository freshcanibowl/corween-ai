"""Subprocess-level MCP stdio smoke test. No Kiro IDE involved."""
import json, subprocess, sys, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def smoke():
    proc=subprocess.Popen([sys.executable,'-m','aaf.mcp_server'],cwd=str(ROOT),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    try:
        def rpc(req):
            proc.stdin.write(json.dumps(req,separators=(',',':'))+'\n');proc.stdin.flush()
            line=proc.stdout.readline()
            if not line:raise AssertionError('MCP stdout closed before response: '+proc.stderr.read()[:200])
            data=json.loads(line)
            assert data.get('id') == req['id'],data
            assert 'error' not in data,data
            return data['result']
        init=rpc({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'coai-offline-probe','version':'0.7.0'}}})
        assert init['serverInfo']['name']=='coai-synthetic-readonly'
        proc.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n');proc.stdin.flush()
        tools=rpc({'jsonrpc':'2.0','id':2,'method':'tools/list'})['tools']
        names={t['name'] for t in tools}
        assert {'coai_preview_care_action','coai_verify_demo_audit'}<=names,names
        preview=rpc({'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':'coai_preview_care_action','arguments':{'pet':'Pika','observation':'Synthetic demo ate half meal'}}})
        payload=json.loads(preview['content'][0]['text'])
        assert payload['external_effect'] is False
        verify=rpc({'jsonrpc':'2.0','id':4,'method':'tools/call','params':{'name':'coai_verify_demo_audit','arguments':{}}})
        assert json.loads(verify['content'][0]['text'])['valid'] is True
        rejected=rpc({'jsonrpc':'2.0','id':5,'method':'tools/call','params':{'name':'nonexistent','arguments':{}}})
        assert rejected['isError'] is True
        assert rpc({'jsonrpc':'2.0','id':6,'method':'ping'})=={}
        print('BUILD07_MCP_SUBPROCESS_GATE=PASS')
        print('KIRO_IDE_GATE=PENDING')
    finally:
        proc.stdin.close()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
        stderr_text=proc.stderr.read()
        proc.stdout.close()
        proc.stderr.close()
        assert proc.returncode == 0, stderr_text[:500]
if __name__=='__main__':smoke()
