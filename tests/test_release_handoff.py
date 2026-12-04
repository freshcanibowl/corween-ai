import json, pathlib, tempfile, unittest
from scripts.kiro_release_snapshot import inspect

ROOT=pathlib.Path(__file__).resolve().parents[1]
class ReleaseHandoffTests(unittest.TestCase):
    def test_portable_package_ready_for_manual_review(self):
        self.assertEqual(inspect(ROOT)['gate'],'READY_FOR_MANUAL_REVIEW')
    def test_absolute_mcp_config_is_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            src=pathlib.Path(d)
            for name in __import__('scripts.kiro_release_snapshot',fromlist=['REQUIRED']).REQUIRED:
                f=src/name;f.parent.mkdir(parents=True,exist_ok=True)
                f.write_text((ROOT/name).read_text(encoding='utf-8'))
            c=src/'.kiro/settings/mcp.json'
            x=json.loads(c.read_text());x['mcpServers']['coai-synthetic-readonly']['env']={'COAI_TRUSTED_DB':r'C:\Users\Asus\private.sqlite3'}
            c.write_text(json.dumps(x))
            self.assertEqual(inspect(src)['gate'],'NO_GO')
    def test_unsafe_autoapproval_is_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            src=pathlib.Path(d)
            for name in __import__('scripts.kiro_release_snapshot',fromlist=['REQUIRED']).REQUIRED:
                f=src/name;f.parent.mkdir(parents=True,exist_ok=True)
                f.write_text((ROOT/name).read_text(encoding='utf-8'))
            c=src/'.kiro/settings/mcp.json';x=json.loads(c.read_text());x['mcpServers']['coai-synthetic-readonly']['autoApprove']=['*'];c.write_text(json.dumps(x))
            self.assertEqual(inspect(src)['gate'],'NO_GO')
    def test_missing_kiro_directory_is_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            result=inspect(d)
            self.assertEqual(result['gate'],'NO_GO')
            self.assertIn('.kiro/settings/mcp.json',result['missing_required_files'])
