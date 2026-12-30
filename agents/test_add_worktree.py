"""Tests of add-worktree.sh (T661). They need a folder that can share files (btrfs): ~/.cache, or WARLORDS_TEST_DIR.

    cd agents && python3 -m unittest test_add_worktree
"""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / 'add-worktree.sh'
ENV = {**{k: v for k, v in os.environ.items() if not k.startswith('GIT_')}, 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_SYSTEM': '/dev/null',
       'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
BIG = os.urandom(300_000)


class AddWorktree(unittest.TestCase):
    where = os.environ.get('WARLORDS_TEST_DIR') or Path.home() / '.cache'

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='add-worktree-', dir=self.where)
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.repo, self.tree = self.top / 'warlords', self.top / 'warlords-T1'
        self.git('init', '-q', '-b', 'main', str(self.repo), at=self.top)
        (self.repo / 'art dir').mkdir()
        (self.repo / 'art dir/big é.png').write_bytes(BIG)
        (self.repo / 'note.txt').write_text('main\n')
        (self.repo / 'run.sh').write_text('#!/bin/sh\n')
        (self.repo / 'run.sh').chmod(0o755)
        (self.repo / 'link').symlink_to('note.txt')
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'start')
        self.git('branch', 'work')

    def git(self, *args, at=None):
        return subprocess.run(['git', *args], cwd=at or self.repo, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def add(self, ref='work'):
        done = subprocess.run([str(SCRIPT), str(self.tree), ref], cwd=self.repo, env=ENV, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)

    def shared(self, path):
        out = subprocess.run(['filefrag', '-v', str(path)], capture_output=True, text=True).stdout
        return bool(re.search(r'\bshared\b', out))

    def test_whole_and_clean_on_its_branch(self):
        self.add()
        self.assertEqual(self.git('branch', '--show-current', at=self.tree), 'work')
        self.assertEqual(self.git('status', '--porcelain', at=self.tree), '')
        self.assertEqual((self.tree / 'art dir/big é.png').read_bytes(), BIG)
        self.assertTrue(os.access(self.tree / 'run.sh', os.X_OK) and (self.tree / 'link').is_symlink())

    def test_big_files_share_the_disk_with_the_primary(self):
        self.add()
        os.sync()
        if not self.shared(self.tree / 'art dir/big é.png'):
            probe = subprocess.run(['cp', '--reflink=always', 'note.txt', str(self.top / 'probe')], cwd=self.repo, capture_output=True)
            if probe.returncode:
                self.skipTest('this disk cannot share files')
            self.fail('the file was written again')

    def test_a_change_in_the_worktree_never_reaches_the_primary(self):
        self.add()
        with open(self.tree / 'art dir/big é.png', 'r+b') as file:
            file.write(b'changed')
        (self.tree / 'note.txt').unlink()
        self.assertEqual((self.repo / 'art dir/big é.png').read_bytes(), BIG)
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_open_work_of_the_primary_does_not_come_along(self):
        (self.repo / 'note.txt').write_text('open work\n')
        (self.repo / 'new.txt').write_text('new\n')
        (self.repo / 'run.sh').unlink()
        self.add()
        self.assertEqual((self.tree / 'note.txt').read_text(), 'main\n')
        self.assertFalse((self.tree / 'new.txt').exists())
        self.assertTrue((self.tree / 'run.sh').exists())
        self.assertEqual((self.repo / 'note.txt').read_text(), 'open work\n')

    def test_a_branch_that_differs_from_the_primary(self):
        self.git('checkout', '-q', 'work')
        (self.repo / 'note.txt').write_text('work\n')
        self.git('rm', '-q', 'run.sh')
        self.git('commit', '-qam', 'work')
        self.git('checkout', '-q', 'main')
        self.add()
        self.assertEqual((self.tree / 'note.txt').read_text(), 'work\n')
        self.assertFalse((self.tree / 'run.sh').exists())
        self.assertEqual(self.git('status', '--porcelain', at=self.tree), '')

    def test_a_commit_gives_a_detached_worktree(self):
        self.add(self.git('rev-parse', 'work'))
        self.assertEqual(self.git('branch', '--show-current', at=self.tree), '')
        self.assertEqual(self.git('status', '--porcelain', at=self.tree), '')

    def test_refuses_a_folder_that_exists(self):
        self.tree.mkdir()
        (self.tree / 'mine.txt').write_text('x')
        done = subprocess.run([str(SCRIPT), str(self.tree), 'work'], cwd=self.repo, env=ENV, capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual([p.name for p in self.tree.iterdir()], ['mine.txt'])


class WithoutSharing(AddWorktree):
    """/dev/shm is memory: nothing can be shared there, and the worktree must still be whole."""
    where = '/dev/shm'


if __name__ == '__main__':
    unittest.main()
