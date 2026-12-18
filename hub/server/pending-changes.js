// Files under content/ that differ from the last commit, with a diff, for the
// Pending changes page. Hub edits stay uncommitted until an agent reviews them.
import { execFile } from 'node:child_process';
import { constants } from 'node:fs';
import { open } from 'node:fs/promises';
import { join } from 'node:path';
import { promisify } from 'node:util';

const run = promisify(execFile);
const diffLimit = 64 * 1024;
const fileLimit = 300;
// Comments are listed in the Feedback inbox instead.
const skipped = /^feedback\//;

function git(content, args, maxBuffer = 4 * 1024 * 1024) {
  return run('git', ['--literal-pathspecs', '-c', 'core.quotepath=off', ...args], {
    cwd: content, timeout: 10_000, maxBuffer, windowsHide: true,
    env: { ...process.env, GIT_OPTIONAL_LOCKS: '0', GIT_TERMINAL_PROMPT: '0' },
  });
}

function cap(diff) {
  return diff.length > diffLimit
    ? { diff: diff.slice(0, diffLimit), truncated: true } : { diff, truncated: false };
}

async function untrackedDiff(content, path) {
  // Read only what the page shows; untracked files can be large models.
  let data;
  try {
    // Git lists a symbolic link as one file; do not follow it out of content/.
    const handle = await open(join(content, path), constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0));
    try {
      const buffer = Buffer.alloc(diffLimit + 1);
      const { bytesRead } = await handle.read(buffer, 0, buffer.length, 0);
      data = buffer.subarray(0, bytesRead);
    } finally {
      await handle.close();
    }
  } catch {
    return '';
  }
  if (data.includes(0)) return 'Binary file ' + path + '\n';
  const text = data.toString('utf8');
  const lines = text.split('\n');
  if (lines.at(-1) === '') lines.pop();
  return `--- /dev/null\n+++ b/${path}\n` + lines.map(line => '+' + line).join('\n') + '\n';
}

async function trackedDiff(content, path) {
  try {
    const { stdout } = await git(content, ['diff', '--no-color', '--no-ext-diff', '--no-textconv', 'HEAD', '--', path],
      diffLimit * 4);
    return stdout;
  } catch (error) {
    if (error.code === 'ERR_CHILD_PROCESS_STDIO_MAXBUFFER') return (error.stdout ?? '').slice(0, diffLimit) + '\n…';
    return '';
  }
}

export async function pendingChanges(content) {
  let prefix;
  try {
    prefix = (await git(content, ['rev-parse', '--show-prefix'])).stdout.trim();
  } catch {
    return { available: false, files: [], message: 'The content folder is not in a git repository.' };
  }
  const { stdout } = await git(content, ['status', '--porcelain=v1', '-z', '--untracked-files=all', '--no-renames', '--', '.']);
  const entries = stdout.split('\0').filter(Boolean).map(entry => ({ code: entry.slice(0, 2), path: entry.slice(3) }))
    .filter(({ path }) => path.startsWith(prefix))
    .map(({ code, path }) => ({ code, path: path.slice(prefix.length) }))
    .filter(({ path }) => path && !skipped.test(path))
    .sort((a, b) => a.path.localeCompare(b.path));
  const files = await Promise.all(entries.slice(0, fileLimit).map(async ({ code, path }) => {
    const untracked = code === '??';
    const status = untracked || code.includes('A') ? 'added' : code.includes('D') ? 'deleted' : 'modified';
    const diff = untracked ? await untrackedDiff(content, path) : await trackedDiff(content, path);
    return { path, status, ...cap(diff) };
  }));
  return { available: true, files, omitted: Math.max(0, entries.length - fileLimit) };
}

export async function pendingChangesRoute(response, content, json) {
  return json(response, 200, await pendingChanges(content));
}
