import { execFile } from 'node:child_process';
import { realpath, stat } from 'node:fs/promises';
import { join } from 'node:path';
import { promisify } from 'node:util';

const run = promisify(execFile);
const contentPath = /^(?:[a-z0-9_-]+\/)+[a-z0-9_-][a-z0-9_.-]*\.(?:json|md)$/i;
const recordDirectories = new Set(['races', 'heroes', 'magic', 'design', 'knowledge', 'world', 'buildings']);
const cache = new Map();
const busy = Symbol('history busy');
let active = 0;

async function history(content, path) {
  if (!path || !contentPath.test(path) || !recordDirectories.has(path.split('/')[0])) return null;
  let file;
  let root;
  try {
    root = await realpath(content);
    file = join(root, path);
    if (await realpath(file) !== file || !(await stat(file)).isFile()) return null;
  } catch (error) {
    if (['ENOENT', 'ENOTDIR', 'ELOOP'].includes(error.code)) return null;
    throw error;
  }

  if (active >= 3) return busy;
  active++;
  try {
    const options = { cwd: root, timeout: 5000, windowsHide: true };
    const revision = await run('git', ['rev-parse', '--verify', 'HEAD'], options);
    const head = revision.stdout.trim();
    const cached = cache.get(file);
    if (cached?.head === head) return cached.changes;
    const { stdout } = await run('git', ['--no-pager', '--literal-pathspecs', 'log',
      '-n', '20', '--follow', '--encoding=UTF-8', '--format=%aI%x00%s', head, '--', path], options);
    const changes = stdout.split(/\r?\n/).filter(Boolean).map(line => {
      const [date, message] = line.split('\0');
      return { date, message };
    });
    cache.set(file, { head, changes });
    return changes;
  } catch (error) {
    if (error.code === 128 && /not a git repository|Needed a single revision/.test(error.stderr)) return [];
    throw error;
  } finally {
    active--;
  }
}

export async function historyRoute(response, searchParams, content, json) {
  const changes = await history(content, searchParams.get('path'));
  if (changes === busy) return json(response, 503, { error: 'History is busy. Try again.' });
  return json(response, changes ? 200 : 404, changes ?? { error: 'Unknown entity' });
}
