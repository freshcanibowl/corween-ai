import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.corween_eligibility_audit import inspect, REQUIRED, PROVENANCE

class EligibilityPreflightTests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root = Path(self.t.name)
        for name in REQUIRED:
            file = self.root / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text('safe', encoding='utf-8')
        (self.root / '.kiro/settings/mcp.json').write_text(json.dumps({'mcpServers': {'demo':{'command':'python','args':['-m','aaf.mcp_server'],'autoApprove':[]}}}))
        with (self.root / PROVENANCE).open('w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(('component','source_path','first_created_utc','source_origin','preexisting_material_used','license_or_permission','verification_reference','status'))
            writer.writerow(('engine','aaf/managed_record.py','2026-11-01','new code','none','owned','source snapshot','VERIFIED'))

    def test_clean_still_manual(self):
        report = inspect(self.root)
        self.assertEqual(report['gate'], 'READY_FOR_MANUAL_REVIEW')
        self.assertFalse(report['native_kiro_verified'])
        self.assertFalse(report['official_new_project_eligibility_verified'])

    def test_unverified_origins_fail(self):
        ledger=self.root / PROVENANCE
        ledger.write_text(ledger.read_text().replace('2026-11-01','TO_VERIFY'))
        self.assertEqual(inspect(self.root)['gate'], 'NO_GO')

    def test_missing_kiro_fails(self):
        (self.root/'.kiro/hooks/run-tests.json').unlink()
        self.assertIn('.kiro/hooks/run-tests.json', inspect(self.root)['missing_required_files'])

    def test_credentials_content_fails_without_exposing_value(self):
        token='ghp_'+'a'*24
        (self.root/'sample.py').write_text('secret="'+token+'"')
        report=inspect(self.root)
        self.assertIn('sample.py',report['possible_secret_file_paths'])
        self.assertNotIn(token,json.dumps(report))

    def test_machine_paths_in_mcp_fail(self):
        cfg=self.root/'.kiro/settings/mcp.json'
        cfg.write_text(json.dumps({'mcpServers':{'demo':{'command':'C:\\Users\\Asus\\python.exe'}}}))
        self.assertIn('machine_specific_mcp_path',inspect(self.root)['mcp_config_issues'])

    def test_auto_approve_fails(self):
        cfg=self.root/'.kiro/settings/mcp.json'
        cfg.write_text(json.dumps({'mcpServers':{'demo':{'command':'python','autoApprove':['*']}}}))
        self.assertIn('unsafe_auto_approval',inspect(self.root)['mcp_config_issues'])

    def test_private_paths_fail(self):
        p=self.root/'.coai-local/secret.txt'
        p.parent.mkdir()
        p.write_text('redacted')
        self.assertIn('.coai-local/secret.txt', inspect(self.root)['private_or_symlink_paths'])

    def test_no_data_file_for_spurious_claim(self):
        (self.root/'evidence.sqlite3').write_bytes(b'123')
        self.assertEqual(inspect(self.root)['gate'], 'NO_GO')

if __name__=='__main__': unittest.main()
