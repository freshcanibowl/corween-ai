import json
import pathlib
import tempfile
import unittest
from scripts.kiro_hook_runner import parse_event, run_hook

class HookReceiptTests(unittest.TestCase):
    def test_event_minimal_metadata_only(self):
        data = parse_event('{"secret":"NOT_TO_LOG", "file":"C:\\\\Private"}')
        self.assertNotIn('NOT_TO_LOG', str(data))
        self.assertEqual(data['event_keys'], ['file', 'secret'])

    def test_invalid_json_does_not_abort(self):
        self.assertEqual(parse_event('{bad')['event_keys'], [])

    def test_hook_command_matches_wrapper(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        data=json.loads((root/'.kiro/hooks/run-tests.json').read_text())
        hook=data['hooks'][0]
        self.assertEqual(hook['trigger'], 'PostFileSave')
        self.assertEqual(hook['action']['command'], 'python scripts/kiro_hook_runner.py')

    def test_dry_run_receipt_is_not_kiro_proof(self):
        with tempfile.TemporaryDirectory() as t:
            base=pathlib.Path(t)
            (base/'tests').mkdir()
            (base/'tests/test_tiny.py').write_text('import unittest\nclass T(unittest.TestCase):\n def test_ok(self): self.assertTrue(True)\n')
            r=run_hook(raw_event='{"trigger":"PostFileSave"}',root=base,output_dir=base/'proof')
            self.assertEqual(r['test_exit_code'],0)
            self.assertIn('caller_not_authenticated',r['source_claim'])
            self.assertTrue(list((base/'proof').glob('*.json')))
            self.assertNotIn('Kiro verified',str(r))
