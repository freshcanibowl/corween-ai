import json, unittest
from pathlib import Path
from scripts.build07_mcp_stdio_smoke import smoke
ROOT=Path(__file__).resolve().parents[1]
class Build07GateTests(unittest.TestCase):
    def test_kio_hook_schema(self):
        doc=json.loads((ROOT/'.kiro/hooks/run-tests.json').read_text(encoding='utf-8'))
        self.assertEqual(doc['version'],'v1')
        self.assertEqual(doc['hooks'][0]['trigger'],'PostFileSave')
        self.assertEqual(doc['hooks'][0]['action']['type'],'command')
    def test_mcp_workspace_config(self):
        doc=json.loads((ROOT/'.kiro/settings/mcp.json').read_text(encoding='utf-8'))
        self.assertEqual(doc['mcpServers']['coai-synthetic-readonly']['args'],['-m','aaf.mcp_server'])
    def test_real_subprocess_protocol(self):
        smoke()
