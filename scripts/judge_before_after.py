"""Synthetic deterministic-structure comparison: baseline intentionally has NO guard.
No claim that any real vendor or deployed system has this vulnerability.
"""
import json, os, tempfile
from pathlib import Path
from unittest.mock import patch
from aaf.managed_record import ManagedRecordFirewall
from aaf.trusted import GateError

def main():
    baseline={'record_id':'DEMO-CARE-001','version':1,'status':'needs_review'}
    # Intentional toy baseline: an agent directly assigns a value without checks.
    baseline['status']='closed';baseline['version']+=1
    baseline_result={'label':'synthetic_unprotected_baseline','initial':'needs_review',
        'result':baseline,'human_approval':False,'not_a_third_party_vulnerability':True}
    with tempfile.TemporaryDirectory() as tmp:
        with patch.dict(os.environ,{'COAI_DEMO_APPROVER_TOKEN':'synthetic-judge-token'}):
            fw=ManagedRecordFirewall(str(Path(tmp)/'judge.sqlite3'))
            p=fw.propose('DEMO-CARE-001','follow_up_status','closed',1,
                         'Synthetic agent suggests closing a managed care record')
            def attempt(fn):
                try:fn();return 'UNEXPECTED_SUCCESS'
                except GateError as exc:return 'BLOCKED: '+str(exc)
            before=fw.record()
            unauthorized=attempt(lambda:fw.execute(p['action_id'],p['contract_hash']))
            bad_approval=attempt(lambda:fw.approve(p['action_id'],p['contract_hash'],'invalid'))
            changed=attempt(lambda:fw.approve(p['action_id'],'a'*64,'synthetic-judge-token'))
            approve=fw.approve(p['action_id'],p['contract_hash'],'synthetic-judge-token')
            receipt=fw.execute(p['action_id'],p['contract_hash'])
            replay=attempt(lambda:fw.execute(p['action_id'],p['contract_hash']))
            audit=fw.verify()
            output={'scenario':'synthetic_managed_record_change','baseline':baseline_result,
                'firewall':{'before':before,'policy':p['policy'],'action_id':p['action_id'],
                    'contract_hash':p['contract_hash'],'unauthorized_execution':unauthorized,
                    'invalid_reviewer':bad_approval,'changed_approval_digest':changed,
                    'approval':approve,'receipt':receipt,'replay':replay,
                    'final_record':fw.record(),'audit':audit},
                'limitations':['All data synthetic','No production integrations',
                    'Shared token is not verified human identity',
                    'SQLite hash chain is not append-only against a privileged administrator',
                    'No Kiro IDE runtime evidence is produced by this script']}
            assert all(output['firewall'][x].startswith('BLOCKED:') for x in
                       ('unauthorized_execution','invalid_reviewer','changed_approval_digest','replay'))
            assert audit['valid'] and not receipt['external_effect']
            print(json.dumps(output,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
