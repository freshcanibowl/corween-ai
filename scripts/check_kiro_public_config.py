"""Detect private machine paths accidentally saved into public MCP config."""
import argparse, json, pathlib, re, sys

def audit(path):
    obj=json.loads(pathlib.Path(path).read_text(encoding='utf-8-sig'))
    servers=obj.get('mcpServers',{})
    issues=[]
    for name, config in servers.items():
        env=config.get('env',{})
        for key,val in env.items():
            if key in ('COAI_TRUSTED_DB','PYTHONPATH') and isinstance(val,str) and (re.search(r'^[a-zA-Z]:[\\/]',val) or val.startswith('/home/') or val.startswith('/Users/')):
                issues.append(f'{name}.{key}: machine-specific absolute path')
    return issues

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',default='.kiro/settings/mcp.json');a=p.parse_args()
    issues=audit(a.config)
    for i in issues: print('BLOCK_PUBLIC_CONFIG: '+i)
    print('PUBLIC_MCP_CONFIG_GATE='+('NO_GO' if issues else 'PASS'))
    sys.exit(1 if issues else 0)
