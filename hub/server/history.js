import { execFile } from 'node:child_process';
import { realpath, stat } from 'node:fs/promises';
import { join } from 'node:path';
import { promisify } from 'node:util';

const run = promisify(execFile);
const contentPath = /^(?:[a-z0-9_-]+\/)+[a-z0-9_-][a-z0-9_.-]*\.(?:json|md)$/i;

async function history(content, path) {
  if (!path || !contentPath.test(path)) return null;
  try {
    const root = await realpath(content);
    const file = join(root, path);
    if (await realpath(file) !== file || !(await stat(file)).isFile()) return null;
    const { stdout } = await run('git', ['--no-pager', '--literal-pathspecs', 'log',
      '-n', '20', '--follow', '--encoding=UTF-8', '--format=%aI%x00%s', 'HEAD', '--', path],
    { cwd: root, timeout: 5000, windowsHide: true });
    return stdout.split(/\r?\n/).filter(Boolean).map(line => {
      const [date, message] = line.split('\0');
      return { date, message };
    });
  } catch (error) {
    if (['ENOENT', 'ENOTDIR', 'ELOOP'].includes(error.code) && error.path !== 'git') return null;
    if (error.code === 128 && /not a git repository|bad revision 'HEAD'/.test(error.stderr)) return [];
    throw error;
  }
}

export async function historyRoute(response, searchParams, content, json) {
  const changes = await history(content, searchParams.get('path'));
  return json(response, changes ? 200 : 404, changes ?? { error: 'Unknown entity' });
}
