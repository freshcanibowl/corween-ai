"""Actual stdio MCP process preflight; NOT a Kiro IDE invocation."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

REQUIRED = {"coai_propose_record_change", "coai_execute_record_change", "coai_verify_record_audit"}

def probe(root, database=None):
    root=Path(root).resolve()
    if database is None:
        with tempfile.TemporaryDirectory() as tmp:
            return _run(root, str(Path(tmp)/"probe.sqlite3"))
    return _run(root,str(Path(database).resolve()))

def _run(root, database):
    env=os.environ.copy();env["COAI_TRUSTED_DB"]=database
    env["PYTHONPATH"]=str(root)
    frames=[
      {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"coai-local-preflight","version":"1"}}},
      {"jsonrpc":"2.0","method":"notifications/initialized"},
      {"jsonrpc":"2.0","id":2,"method":"tools/list"},
      {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"coai_verify_record_audit","arguments":{}}},
    ]
    proc=subprocess.run([sys.executable,"-m","aaf.mcp_server"],input="\n".join(map(json.dumps,frames))+"\n",text=True,capture_output=True,cwd=root,env=env,timeout=15)
    if proc.returncode != 0: raise RuntimeError("MCP_SUBPROCESS_FAILED: " + proc.stderr[:500])
    try:res=[json.loads(x) for x in proc.stdout.splitlines() if x.strip()]
    except ValueError as e:raise RuntimeError("MCP_INVALID_JSON") from e
    if [x.get('id') for x in res] != [1,2,3]:raise RuntimeError("MCP_RESPONSE_SEQUENCE_INVALID")
    if 'result' not in res[0] or res[0]['result'].get('protocolVersion')!='2025-06-18':raise RuntimeError("MCP_HANDSHAKE_INVALID")
    names={t['name'] for t in res[1]['result']['tools']}
    if not REQUIRED.issubset(names):raise RuntimeError('MCP_REQUIRED_TOOLS_MISSING')
    tool=res[2].get('result',{})
    if tool.get('isError') or not tool.get('content'):raise RuntimeError('MCP_AUDIT_CALL_FAILED')
    return {"gate":"LOCAL_MCP_SUBPROCESS_PASS","not_kiro_ide":True,"protocol":"2025-06-18","required_tools_found":sorted(REQUIRED),"response_ids":[1,2,3],"database_isolated":True,"mcp_stdout_json_only":True}

if __name__=='__main__':
    print(json.dumps(probe(Path(__file__).resolve().parent.parent),indent=2))
