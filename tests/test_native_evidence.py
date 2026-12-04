import json, tempfile, unittest
from pathlib import Path
from scripts.native_evidence import BASE_FILES, EVIDENCE_FILES, baseline, check

class NativeEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.repo=Path(self.tmp.name)/"repo";self.repo.mkdir()
        self.ev=Path(self.tmp.name)/"evidence";self.ev.mkdir()
        for p in BASE_FILES:
            f=self.repo/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text("baseline\n")
    def tearDown(self):self.tmp.cleanup()
    def save(self):
        (self.ev/'pre_kiro_baseline.json').write_text(json.dumps({"schema":"coai-native-evidence-v1","sha256":baseline(self.repo)}))
    def test_missing_baseline_fails_closed(self):self.assertEqual(check(self.repo,self.ev)['gate'],'NO_GO')
    def test_unmodified_source_fails_closed(self):
        self.save();self.assertEqual(check(self.repo,self.ev)['reason'],'no_implementation_diff')
    def test_only_doc_diff_fails_closed(self):
        self.save();(self.repo/BASE_FILES[-1]).write_text('changed');self.assertEqual(check(self.repo,self.ev)['reason'],'no_implementation_diff')
    def test_source_changed_no_evidence_fails_closed(self):
        self.save();(self.repo/BASE_FILES[0]).write_text('changed');self.assertEqual(check(self.repo,self.ev)['reason'],'raw_kiro_evidence_missing')
    def test_all_artifacts_never_auto_pass(self):
        self.save();(self.repo/BASE_FILES[0]).write_text('changed')
        for name in EVIDENCE_FILES:(self.ev/name).write_text('example placeholder')
        self.assertEqual(check(self.repo,self.ev)['gate'],'MANUAL_REVIEW_REQUIRED')
    def test_empty_receipt_is_missing(self):
        self.save();(self.repo/BASE_FILES[0]).write_text('changed')
        for name in EVIDENCE_FILES:(self.ev/name).write_text('')
        self.assertEqual(check(self.repo,self.ev)['reason'],'raw_kiro_evidence_missing')
    def test_wrong_schema_rejected(self):
        (self.ev/'pre_kiro_baseline.json').write_text(json.dumps({'schema':'other','sha256':{}}))
        self.assertEqual(check(self.repo,self.ev)['reason'],'unsupported_schema')
