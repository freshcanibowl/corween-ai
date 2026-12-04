import tempfile
import unittest
from pathlib import Path
from scripts.corween_build04_gate import evaluate, provenance_status, sha256


def suite(code, tests=8, failures=0):
    return {'returncode':code, 'tests_run':tests, 'failures':failures, 'errors':0}


class Build04LocalEvidenceGateTests(unittest.TestCase):
    def setUp(self):
        self.native = {'baseline_exists':True, 'native_files_present':{'a':True}, 'native_origin_authenticated':False}
        self.provenance = {'gate':'PENDING'}

    def test_expected_red_is_not_a_kiro_pass(self):
        report = evaluate('baseline', suite(0,128), suite(1,8,6), self.native, self.provenance)
        self.assertEqual(report['gate'], 'LOCAL_RED_BASELINE_PASS')
        self.assertEqual(report['kiro_native_gate'], 'PENDING')

    def test_unexpected_green_before_kiro_is_not_expected_red(self):
        report = evaluate('baseline', suite(0,128), suite(0,8), self.native, self.provenance)
        self.assertEqual(report['gate'], 'NO_GO')

    def test_postkiro_red_is_no_go(self):
        report = evaluate('postkiro', suite(0,128), suite(1,8,6), self.native, self.provenance)
        self.assertEqual(report['reason'], 'acceptance_not_green')

    def test_postkiro_green_without_evidence_is_no_go(self):
        self.native['native_files_present']['a'] = False
        report = evaluate('postkiro', suite(0,136), suite(0,8), self.native, self.provenance)
        self.assertEqual(report['reason'], 'missing_kiro_evidence_files')

    def test_evidence_present_never_authenticates_kiro(self):
        report = evaluate('postkiro', suite(0,136), suite(0,8), self.native, self.provenance)
        self.assertEqual(report['gate'], 'MANUAL_REVIEW_REQUIRED')
        self.assertEqual(report['kiro_native_gate'], 'PENDING')

    def test_no_baseline_blocks_postkiro(self):
        self.native['baseline_exists'] = False
        report = evaluate('postkiro', suite(0,136), suite(0,8), self.native, self.provenance)
        self.assertEqual(report['reason'], 'missing_pre_kiro_baseline')

    def test_regression_failure_blocks_all(self):
        report = evaluate('postkiro', suite(1,136,1), suite(0,8), self.native, self.provenance)
        self.assertEqual(report['reason'], 'regression_not_green')

    def test_origin_ledger_unknown_must_be_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'origin.csv'
            path.write_text('component,first_created_utc,source_origin,license_or_permission,verification_reference,status\ncore,TO_VERIFY,TO_VERIFY,TO_VERIFY,TO_VERIFY,PENDING\n', encoding='utf8')
            self.assertEqual(provenance_status(path)['gate'], 'PENDING')

    def test_origin_ledger_missing_no_go(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(provenance_status(Path(tmp)/'missing.csv')['gate'], 'NO_GO')

    def test_sha256_determinism(self):
        self.assertEqual(sha256(b'a'), sha256(b'a'))
        self.assertNotEqual(sha256(b'a'), sha256(b'b'))
