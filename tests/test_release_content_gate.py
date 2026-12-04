import tempfile
import unittest
from pathlib import Path
from scripts.release_content_gate import audit_directory, audit_zip, REQUIRED
import zipfile

class ReleaseContentGateTests(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory()
        self.root=Path(self.d.name)/'corween-ai';self.root.mkdir()
        for name in REQUIRED:
            p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('safe content\n')
    def tearDown(self):self.d.cleanup()
    def test_minimal_clean_release(self):self.assertEqual(audit_directory(self.root)['gate'],'PASS')
    def test_private_database_is_blocked(self):
        p=self.root/'.coai-local'/'demo.sqlite3';p.parent.mkdir();p.write_bytes(b'private')
        self.assertEqual(audit_directory(self.root)['gate'],'FAIL')
    def test_nested_secret_is_blocked(self):
        p=self.root/'docs'/'temp.md';p.parent.mkdir();p.write_text('GITHUB_' + 'TOKEN=' + 'ghp_' + 'abcdefghijklmnopqrstuvwxyz')
        self.assertTrue(any('SECRET_PATTERN' in x for x in audit_directory(self.root)['issues']))
    def test_missing_required_is_blocked(self):
        (self.root/'LICENSE').unlink()
        self.assertIn('MISSING:LICENSE', audit_directory(self.root)['issues'])
    def test_symlink_is_blocked(self):
        p=self.root/'linked'
        try:
            p.symlink_to(self.root/'LICENSE')
        except OSError:
            self.skipTest('symlink privilege unavailable on this Windows account')
        self.assertEqual(audit_directory(self.root)['gate'],'FAIL')
    def test_clean_zip_is_accepted(self):
        zpath=Path(self.d.name)/'clean.zip'
        with zipfile.ZipFile(zpath,'w') as z:
            for p in self.root.rglob('*'):
                if p.is_file():z.write(p,'corween-ai/'+p.relative_to(self.root).as_posix())
        self.assertEqual(audit_zip(zpath)['gate'],'PASS')
    def test_zip_sensitive_path_is_blocked(self):
        zpath=Path(self.d.name)/'unsafe.zip'
        with zipfile.ZipFile(zpath,'w') as z:
            for p in self.root.rglob('*'):
                if p.is_file():z.write(p,'corween-ai/'+p.relative_to(self.root).as_posix())
            z.writestr('corween-ai/.env.local','SECRET=abc')
        self.assertEqual(audit_zip(zpath)['gate'],'FAIL')
    def test_zip_path_traversal_is_blocked(self):
        zpath=Path(self.d.name)/'traversal.zip'
        with zipfile.ZipFile(zpath,'w') as z:
            for p in self.root.rglob('*'):
                if p.is_file():z.write(p,'corween-ai/'+p.relative_to(self.root).as_posix())
            z.writestr('corween-ai/../outside.txt','x')
        self.assertEqual(audit_zip(zpath)['gate'],'FAIL')

if __name__=='__main__':unittest.main()
