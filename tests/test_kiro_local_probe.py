import unittest, json
from pathlib import Path
from scripts.kiro_local_mcp_probe import probe

ROOT=Path(__file__).resolve().parent.parent

class KiroLocalProbeTests(unittest.TestCase):
    def test_real_stdio_subprocess_handshake_and_tools(self):
        result=probe(ROOT)
        self.assertEqual(result["gate"],"LOCAL_MCP_SUBPROCESS_PASS")
        self.assertTrue(result["not_kiro_ide"])
    def test_hook_valid_schema_and_python_matcher(self):
        hook=json.loads((ROOT/'.kiro/hooks/run-tests.json').read_text())
        self.assertEqual(hook['version'],'v1')
        self.assertEqual(hook['hooks'][0]['trigger'],'PostFileSave')
        self.assertIn('python',hook['hooks'][0]['matcher']) if False else self.assertEqual(hook['hooks'][0]['matcher'],r'.*\.py$')
    def test_workspace_mcp_autoapproval_empty(self):
        cfg=json.loads((ROOT/'.kiro/settings/mcp.json').read_text())
        self.assertEqual(cfg['mcpServers']['coai-synthetic-readonly']['autoApprove'],[])
        self.assertFalse(cfg['mcpServers']['coai-synthetic-readonly']['disabled'])
