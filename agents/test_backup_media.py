"""Tests of backup-media.sh (T661) in temporary folders.

    cd agents && python3 -m unittest test_backup_media
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / 'backup-media.sh'


class BackupMedia(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='backup-media-')
        self.addCleanup(folder.cleanup)
        self.media, self.disk = Path(folder.name) / 'media', Path(folder.name) / 'disk'
        self.disk.mkdir()
        for n in range(10):
            self.put(f'art/unit/v{n}.glb', f'model {n}')

    def put(self, name, text):
        path = self.media / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_it(self, **env):
        return subprocess.run([str(SCRIPT)], capture_output=True, text=True, timeout=60, env={
            **os.environ, 'WARLORDS_MEDIA': str(self.media), 'WARLORDS_BACKUP_DISK': str(self.disk), 'WARLORDS_BACKUP_ANY_FOLDER': '1', **env})

    def backup(self):
        done = self.run_it()
        self.assertEqual(done.returncode, 0, done.stderr)
        return self.disk / 'warlords-backup'

    def test_copies_everything_and_says_when(self):
        there = self.backup()
        self.assertEqual((there / 'current/art/unit/v3.glb').read_text(), 'model 3')
        self.assertTrue((there / 'last-ok').read_text().strip())

    def test_what_changed_or_went_is_kept_apart(self):
        self.backup()
        self.put('art/unit/v1.glb', 'another model')
        (self.media / 'art/unit/v2.glb').unlink()
        there = self.backup()
        self.assertEqual((there / 'current/art/unit/v1.glb').read_text(), 'another model')
        self.assertFalse((there / 'current/art/unit/v2.glb').exists())
        self.assertEqual(sorted(p.read_text() for p in (there / 'changed').rglob('*.glb')), ['model 1', 'model 2'])

    def test_refuses_when_most_of_the_media_is_gone(self):
        there = self.backup()
        for n in range(8):
            (self.media / f'art/unit/v{n}.glb').unlink()
        done = self.run_it()
        self.assertEqual(done.returncode, 1)
        self.assertIn('files', done.stderr)
        self.assertEqual(len(list((there / 'current').rglob('*.glb'))), 10)

    def test_refuses_when_the_disk_is_not_mounted(self):
        done = self.run_it(WARLORDS_BACKUP_ANY_FOLDER='')
        self.assertEqual(done.returncode, 1)
        self.assertIn('not mounted', done.stderr)
        self.assertEqual(list(self.disk.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
