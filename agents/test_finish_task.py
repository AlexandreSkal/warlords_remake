"""Tests of finish-task.py (T660), each in a repository of its own in a temporary folder.

    cd agents && python3 -m unittest test_finish_task
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / 'finish-task.py'


class FinishTask(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='finish-task-')
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.repo = self.top / 'warlords'
        self.media = self.top / 'warlords-media'
        self.cache = self.top / 'home/.cache/warlords-T008'
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith('GIT_')}, 'HOME': str(self.top / 'home'),
                    'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_SYSTEM': '/dev/null', 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t',
                    'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
        self.git('init', '-q', '--bare', str(self.top / 'origin.git'), at=self.top)
        self.git('init', '-q', '-b', 'main', str(self.repo), at=self.top)
        self.put(self.repo / '.gitignore', 'Content/\nSaved/\n__pycache__/\n')
        self.git('remote', 'add', 'origin', str(self.top / 'origin.git'))
        self.tree = self.add_task('T008')

    def put(self, path, text='x'):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def git(self, *args, at=None):
        return subprocess.run(['git', *args], cwd=at or self.repo, env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def set_status(self, number, status, branch=None, push=True):
        self.put(self.repo / f'tasks/{number}-job.md', f'---\nid: {number}\nstatus: {status}   # note\nbranch: {branch or f"claude/{number}-job"}\n---\n')
        self.git('add', '-A')
        self.git('commit', '-q', '--allow-empty', '-m', f'{number} {status}')
        if push:
            self.git('push', '-q', 'origin', 'main')

    def add_task(self, number, status='done'):
        self.set_status(number, status)
        tree = self.top / f'warlords-{number}'
        self.git('worktree', 'add', '-q', '-b', f'claude/{number}-job', str(tree), 'main')
        return tree

    def run_it(self, *args, at=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=at or self.repo, env=self.env, capture_output=True, text=True, timeout=60)

    def refused(self, word, *args):
        done = self.run_it(*(args or ['T008']))
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(word, done.stdout)
        self.assertTrue(self.tree.is_dir())
        self.assertIn('claude/T008-job', self.git('branch', '--list', '--format=%(refname:short)'))

    def test_removes_worktree_branch_and_scratch(self):
        self.put(self.tree / 'Saved/log.txt')
        self.put(self.tree / 'a/__pycache__/a.pyc')
        self.put(self.tree / 'Content/unit.uasset')
        self.put(self.repo / 'Content/unit.uasset')
        self.put(self.cache / 'bake.png')
        done = self.run_it('T008')
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.cache.exists())
        self.assertEqual(self.git('branch', '--format=%(refname:short)'), 'main')
        self.assertTrue((self.repo / 'Content/unit.uasset').exists())

    def test_check_deletes_nothing(self):
        self.put(self.cache / 'bake.png')
        done = self.run_it('T008', '--check')
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertTrue(self.tree.is_dir() and self.cache.is_dir())

    def test_refuses_a_task_not_done(self):
        self.set_status('T008', 'review')
        self.refused('review')

    def test_refuses_when_another_task_of_the_branch_is_open(self):
        self.set_status('T009', 'review', branch='claude/T008-job')
        self.refused('T009')

    def test_refuses_uncommitted_work(self):
        self.put(self.tree / 'new.txt')
        self.refused('not committed')

    def test_refuses_work_not_merged(self):
        self.git('commit', '-q', '--allow-empty', '-m', 'more', at=self.tree)
        self.refused('not in main')

    def test_refuses_when_main_is_not_pushed(self):
        self.git('commit', '-q', '--allow-empty', '-m', 'more', at=self.tree)
        self.git('merge', '-q', '--no-ff', '-m', 'merge', 'claude/T008-job')
        self.refused('not pushed')

    def test_refuses_ignored_files_that_exist_only_there(self):
        self.put(self.tree / 'Content/only.uasset')
        self.refused('Content/only.uasset')

    def test_refuses_test_layouts_of_the_owner(self):
        self.put(self.tree / 'Saved/TestLayouts.json')
        self.refused('TestLayouts.json')

    def test_refuses_while_a_process_works_there(self):
        child = subprocess.Popen(['sleep', '60'], cwd=self.tree)
        self.addCleanup(lambda: (child.kill(), child.wait()))
        self.refused('in use')

    def test_keeps_scratch_with_a_model_that_is_not_in_media(self):
        self.put(self.cache / 'sub/unit.blend', 'model')
        done = self.run_it('T008')
        self.assertEqual(done.returncode, 1)
        self.assertIn('unit.blend', done.stdout)
        self.assertTrue(self.cache.is_dir())
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.run_it('T008', '--scratch-checked').returncode, 0)
        self.assertFalse(self.cache.exists())

    def test_deletes_scratch_whose_model_is_in_media(self):
        self.put(self.cache / 'unit.blend', 'model')
        self.put(self.media / 'art/v001.blend', 'model')
        self.assertEqual(self.run_it('T008').returncode, 0)
        self.assertFalse(self.cache.exists())

    def test_a_link_is_removed_but_not_what_it_points_to(self):
        self.put(self.repo / 'Content/unit.uasset')
        os.symlink(self.repo / 'Content', self.tree / 'Content')
        (self.repo / '.git/info/exclude').write_text('Content\n')
        done = self.run_it('T008')
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((self.repo / 'Content/unit.uasset').exists())

    def test_done_takes_only_finished_tasks(self):
        other = self.add_task('T010', 'review')
        done = self.run_it('--done')
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse(self.tree.exists())
        self.assertTrue(other.is_dir())

    def test_review_goes_only_when_asked_and_keeps_the_branch(self):
        self.set_status('T008', 'review')
        self.put(self.cache / 'bake.png')
        done = self.run_it('T008', '--review')
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse(self.tree.exists() or self.cache.exists())
        self.assertIn('claude/T008-job', self.git('branch', '--format=%(refname:short)'))

    def test_review_still_refuses_open_work(self):
        self.set_status('T008', 'review')
        self.put(self.tree / 'new.txt')
        self.refused('not committed', 'T008', '--review')
        self.git('clean', '-fdq', at=self.tree)
        self.set_status('T008', 'in-progress')
        self.refused('in-progress', 'T008', '--review')

    def test_bad_number(self):
        self.assertEqual(self.run_it('../x').returncode, 2)


if __name__ == '__main__':
    unittest.main()
