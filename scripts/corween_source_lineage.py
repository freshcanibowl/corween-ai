"""Compare a CorWeen working tree with supplied predecessor ZIP archives.

This is a content-fingerprint comparison, NOT a timestamp or copyright verifier.
No input archives are modified; no ledger rows are automatically approved.
"""
from __future__ import annotations
import argparse, hashlib, json, zipfile
from pathlib import Path

TARGETS = {
    'managed-record-engine': 'aaf/managed_record.py',
    'mcp-server': 'aaf/mcp_server.py',
    'reviewer-ui': 'aaf/reviewer.py',
    'http-server': 'aaf/server.py',
    'kiro-artifacts': '.kiro/settings/mcp.json',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def scan(root: Path, archives: list[Path]):
    items=[]
    for label, rel in TARGETS.items():
        target=root / rel
        if not target.is_file():
            items.append({'component':label,'path':rel,'error':'target_missing'});continue
        current=sha(target.read_bytes())
        candidates=[]
        for zpath in archives:
            try:
                with zipfile.ZipFile(zpath) as z:
                    matches=sorted(n for n in z.namelist() if n==rel or n.endswith('/'+rel))
                    if matches:
                        info=z.getinfo(matches[0]); ancestor=sha(z.read(info))
                        candidates.append({'archive':zpath.name,'entry':matches[0],
                            'sha256':ancestor,'identical_bytes':current==ancestor,
                            'zip_entry_timestamp_untrusted': '%04d-%02d-%02dT%02d:%02d:%02d'%info.date_time})
            except (OSError,zipfile.BadZipFile,RuntimeError):
                candidates.append({'archive':zpath.name,'error':'archive_unreadable'})
        items.append({'component':label,'path':rel,'current_sha256':current,'comparisons':candidates,
                      'matches_predecessor_zip':any(c.get('identical_bytes') and c['archive'].startswith('CoAi_') for c in candidates)})
    return {'schema':'corween-source-lineage-observation-v1',
            'evidence_class':'LOCAL_HASH_COMPARISON_ONLY',
            'official_new_project_eligibility_verified':False,
            'source_origin_verified':False,
            'disclaimer':'ZIP entry timestamps and snapshot hash matches are not reliable proof of first creation, Kiro use, ownership or official eligibility.',
            'items':items}

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--archives-dir',type=Path,required=True);p.add_argument('--output',type=Path)
    args=p.parse_args()
    archives=sorted([*args.archives_dir.glob('CoAi_*.zip'),*args.archives_dir.glob('CorWeen_*.zip')])
    result=scan(args.root,archives)
    payload=json.dumps(result,indent=2,ensure_ascii=False)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(payload,encoding='utf-8')
    print(json.dumps({'checked_archives':len(archives),'items':[{k:x[k] for k in ('component','matches_predecessor_zip') if k in x} for x in result['items']], 'origin_gate':'PENDING'},indent=2))
    return 0
if __name__=='__main__':raise SystemExit(main())
