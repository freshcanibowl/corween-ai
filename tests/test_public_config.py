import json, pathlib, tempfile, unittest
from scripts.check_kiro_public_config import audit

class PublicConfigTests(unittest.TestCase):
    def test_reject_windows_absolute_database(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/'mcp.json'
            p.write_text(json.dumps({'mcpServers':{'x':{'env':{'COAI_TRUSTED_DB':r'C:\Users\Me\demo.sqlite3'}}}}))
            self.assertEqual(len(audit(p)),1)

    def test_accept_repo_default(self):
        p=pathlib.Path(__file__).resolve().parents[1]/'.kiro/settings/mcp.json'
        self.assertEqual(audit(p),[])
