import unittest
from scripts.build10_submission_gate import check
class TestSubmissionGate(unittest.TestCase):
    def test_empty_is_no_go(self):
        self.assertIn('repo_url',check({}))
    def test_bad_repo_url_rejected(self):
        self.assertIn('repo_url_invalid_url',check({'repo_url':'https://notgithub.com/example'}))
    def test_unverified_review_cannot_pass(self):
        self.assertIn('license_reviewed',check({'license_reviewed':False}))
    def test_no_fake_receipt(self):
        self.assertIn('kiro_mcp_receipt_file_missing',check({'kiro_mcp_receipt':'evidence/kiro/nonexistent.log'}))
