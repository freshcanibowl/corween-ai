"""Offline source baseline and evidence completeness audit. NOT Kiro attestation."""
from pathlib import Path
import argparse, hashlib, json, re, sys, datetime

TRACK=("aaf/", "tests/", ".kiro/")
BASE_FILES=("aaf/reviewer.py", "aaf/managed_record.py", "tests/test_timeline.py", ".kiro/specs/judge-managed-record-firewall/tasks.md")
EVIDENCE_FILES=("kiro_spec_session.txt", "kiro_hook_output.txt", "kiro_mcp_response.json", "kiro_development_notes.md")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def baseline(repo):
    return {p: digest(repo/p) for p in BASE_FILES}

def check(repo, evidence_dir):
    base_path=evidence_dir/"pre_kiro_baseline.json"
    if not base_path.exists():
        return {"gate":"NO_GO","reason":"missing_baseline","files":{}}
    data=json.loads(base_path.read_text(encoding="utf8"))
    if data.get("schema") != "coai-native-evidence-v1":
        return {"gate":"NO_GO","reason":"unsupported_schema","files":{}}
    prior=data.get("sha256",{})
    changed=[]
    for rel in BASE_FILES:
        if (repo/rel).exists() and prior.get(rel) and digest(repo/rel)!=prior[rel]:changed.append(rel)
    present={name: (evidence_dir/name).is_file() and (evidence_dir/name).stat().st_size>0 for name in EVIDENCE_FILES}
    if not any(n.startswith("aaf/") or n.startswith("tests/") for n in changed):
        gate="NO_GO";reason="no_implementation_diff"
    elif not all(present.values()):
        gate="NO_GO";reason="raw_kiro_evidence_missing"
    else:
        gate="MANUAL_REVIEW_REQUIRED";reason="file_presence_cannot_prove_kiro_origin"
    return {"gate":gate,"reason":reason,"changed_files":changed,"raw_evidence_present":present,
            "note":"Raw files and hash changes cannot authenticate Kiro. Review genuine Kiro session and verify recorded tool execution independently."}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=("baseline","check"))
    parser.add_argument("--repo",default=".")
    parser.add_argument("--evidence-dir",default=".coai-local/native-proof")
    a=parser.parse_args()
    repo=Path(a.repo).resolve(); ev=Path(a.evidence_dir).resolve()
    if a.command=="baseline":
        ev.mkdir(parents=True,exist_ok=True)
        output=ev/"pre_kiro_baseline.json"
        if output.exists():
            print("BASELINE_ALREADY_EXISTS_NO_OVERWRITE",file=sys.stderr);return 2
        output.write_text(json.dumps({"schema":"coai-native-evidence-v1","sha256":baseline(repo),
            "captured_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "warning":"Local baseline, not Kiro generated evidence."},indent=2)+"\n",encoding="utf8")
        print("COAI_KIRO_BASELINE=CAPTURED_LOCAL_ONLY");print(output);return 0
    report=check(repo,ev)
    print(json.dumps(report,indent=2))
    return 0 if report['gate']=="MANUAL_REVIEW_REQUIRED" else 1

if __name__=='__main__':sys.exit(main())
