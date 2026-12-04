import unittest
from pathlib import Path
class Build06Structure(unittest.TestCase):
 def test_gate_script_exists(self):self.assertTrue((Path(__file__).resolve().parents[1]/'scripts/Build06-LocalGate.ps1').exists())
 def test_runtime_receipt_pending(self):
  p=(Path(__file__).resolve().parents[1]/'evidence/KIRO_RUNTIME_RECEIPT_TEMPLATE.md').read_text()
  self.assertIn('NOT YET VERIFIED',p)
 def test_release_plan(self):self.assertTrue((Path(__file__).resolve().parents[1]/'docs/BUILD06_RELEASE_GATE.md').is_file())
