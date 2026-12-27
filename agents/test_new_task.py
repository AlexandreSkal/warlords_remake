"""Tests of new-task.sh (T549), each in a repository of its own in a temporary folder.

    cd agents && python3 -m unittest test_new_task
"""
import os
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / 'new-task.sh'
ENV = {**{k: v for k, v in os.environ.items() if not k.startswith('GIT_')}, 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_SYSTEM': '/dev/null',
       'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}


class NewTask(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='new-task-')
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.repo = self.top / 'warlords'
        self.git('init', '-q', '--bare', str(self.top / 'origin.git'), at=self.top)
        self.git('init', '-q', '-b', 'main', str(self.repo), at=self.top)
        (self.repo / 'tasks').mkdir()
        (self.repo / 'tasks/TEMPLATE.md').write_text('id: T000\n')
        (self.repo / 'tasks/T007-old.md').write_text('id: T007\n')
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'start')
        self.git('remote', 'add', 'origin', str(self.top / 'origin.git'))
        self.git('push', '-q', 'origin', 'main')

    def git(self, *args, at=None):
        return subprocess.run(['git', *args], cwd=at or self.repo, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def run_it(self, *args, at=None):
        return subprocess.run([str(SCRIPT), *args], cwd=at or self.repo, env=ENV, capture_output=True, text=True, timeout=60)

    def new(self, *args, at=None):
        done = self.run_it(*args, at=at)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip().split(' ')

    def branches(self):
        return self.git('for-each-ref', '--format=%(refname:short)', 'refs/heads').split()

    def test_gives_number_branch_and_folder(self):
        done = self.run_it('claude', 'new-thing')
        folder = self.top / 'warlords-T008'
        self.assertEqual(done.stdout, f'T008 claude/T008-new-thing {folder}\n')
        self.assertEqual(self.git('branch', '--show-current', at=folder), 'claude/T008-new-thing')
        self.assertEqual(self.git('rev-parse', 'HEAD', at=folder), self.git('rev-parse', 'main'))

    def test_ten_at_once_get_ten_numbers(self):
        with ThreadPoolExecutor(10) as pool:
            got = list(pool.map(lambda i: self.new('codex' if i % 2 else 'claude', f'job-{i}'), range(10)))
        self.assertEqual(sorted(number for number, _, _ in got), [f'T{n:03}' for n in range(8, 18)])
        self.assertEqual(len({branch for _, branch, _ in got}), 10)
        for _, branch, folder in got:
            self.assertEqual(self.git('branch', '--show-current', at=folder), branch)

    def test_number_taken_only_by_a_remote_branch(self):
        self.git('push', '-q', 'origin', 'main:refs/heads/codex/T020-elsewhere')      # not fetched here
        self.assertEqual(self.new('claude', 'a')[0], 'T021')

    def test_number_taken_only_by_a_local_branch(self):
        self.git('branch', 'claude/T030-mine')
        self.assertEqual(self.new('claude', 'a')[0], 'T031')

    def test_number_taken_only_by_a_folder(self):
        (self.top / 'warlords-T040').mkdir()
        self.assertEqual(self.new('claude', 'a')[0], 'T041')

    def test_number_taken_only_by_an_uncommitted_task_of_another_worktree(self):
        _, _, folder = self.new('claude', 'a')
        (Path(folder) / 'tasks/T050-later.md').write_text('id: T050\n')
        self.assertEqual(self.new('claude', 'b')[0], 'T051')

    def test_number_taken_only_by_a_reservation(self):
        self.assertEqual(self.new('codex', 'later', '--no-worktree'), ['T008'])
        self.assertEqual(self.branches(), ['main'])
        self.assertFalse((self.top / 'warlords-T008').exists())
        self.assertEqual(self.new('claude', 'a')[0], 'T009')

    def test_from_another_worktree(self):
        _, _, folder = self.new('claude', 'a')
        self.assertEqual(self.new('claude', 'b', at=Path(folder) / 'tasks'), ['T009', 'claude/T009-b', str(self.top / 'warlords-T009')])

    def test_works_without_the_remote(self):
        self.git('remote', 'set-url', 'origin', str(self.top / 'gone.git'))
        self.assertEqual(self.new('claude', 'a')[0], 'T008')

    def test_a_failure_halfway_leaves_nothing_behind(self):
        hook = self.repo / '.git/hooks/post-checkout'
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        done = self.run_it('claude', 'broken')
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(done.stdout, '')
        self.assertEqual(self.branches(), ['main'])
        self.assertFalse((self.top / 'warlords-T008').exists())
        self.assertEqual(self.git('worktree', 'list').count('\n'), 0)
        hook.unlink()
        self.assertEqual(self.new('claude', 'again')[0], 'T009', 'the number of the failed one is not used again')

    def test_leaves_the_primary_checkout_alone(self):
        self.git('checkout', '-q', '-b', 'other')
        (self.repo / 'notes.txt').write_text('mine')
        self.new('claude', 'a')
        self.assertEqual(self.git('branch', '--show-current'), 'other')
        self.assertEqual(self.git('status', '--short'), '?? notes.txt')

    def test_refuses_wrong_words(self):
        for args in ([], ['claude'], ['gemini', 'a'], ['claude', 'Bad Slug'], ['claude', '../x'], ['claude', 'a', '--what']):
            done = self.run_it(*args)
            self.assertNotEqual(done.returncode, 0, args)
            self.assertEqual(done.stdout, '')
        self.assertEqual(self.new('claude', 'a')[0], 'T008')


if __name__ == '__main__':
    unittest.main()
