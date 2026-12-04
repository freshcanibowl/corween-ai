"""Fail-closed, locally verifiable Kiroween submission evidence gate."""
import argparse, json, pathlib, sys, urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1]
REQUIRED=['repo_url','demo_url','kiro_mcp_receipt','kiro_hook_receipt','kiro_spec_receipt','demo_video_url','license_reviewed','prior_work_disclosed','human_reviewed']
def check(d):
    missing=[]
    for k in REQUIRED:
        v=d.get(k)
        if not v or (k.endswith('_reviewed') or k=='prior_work_disclosed') and v is not True:
            missing.append(k)
    def host(k,allowed):
        v=d.get(k)
        if not isinstance(v,str): return
        u=urllib.parse.urlparse(v)
        if u.scheme!='https' or u.hostname not in allowed: missing.append(k+'_invalid_url')
    host('repo_url',{'github.com'}); host('demo_video_url',{'youtube.com','www.youtube.com','youtu.be'});
    host('demo_url',{'github.io'})
    for k in ('kiro_mcp_receipt','kiro_hook_receipt','kiro_spec_receipt'):
        v=d.get(k)
        if isinstance(v,str):
            p=(ROOT/v).resolve()
            if not p.is_relative_to(ROOT) or not p.is_file() or not p.stat().st_size:missing.append(k+'_file_missing')
    return sorted(set(missing))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--evidence',default='evidence/build10_submission.json');a=p.parse_args()
    path=ROOT/a.evidence
    if not path.is_file():print('BUILD10_SUBMISSION_GATE=NO_GO');print('REASON=Evidence JSON not present');sys.exit(2)
    issues=check(json.loads(path.read_text('utf-8')))
    print('BUILD10_SUBMISSION_GATE='+('GO' if not issues else 'NO_GO'))
    for issue in issues:print('MISSING_OR_INVALID='+issue)
    sys.exit(1 if issues else 0)
