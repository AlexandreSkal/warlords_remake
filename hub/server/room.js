// Is there room for one more chat of a whole race (T654)? Free memory, as agents/with-ram.py counts
// it, and the usage of Claude, as agents/runner/usage_guard.py reads it.
import { execFile } from 'node:child_process';
import { join } from 'node:path';

const usageLimit = Number(process.env.HUB_RACE_USAGE || 85);
const run = (file, args, timeout) => new Promise(resolve => {
  execFile(file, args, { timeout }, (error, stdout) => resolve({ code: error ? error.code ?? 1 : 0, text: String(stdout) }));
});

// Returns a function that gives null, or why there is no room. HUB_RACE_ROOM=free is for tests.
export function roomCheck(project) {
  let usage = { at: -Infinity, text: null };
  return async () => {
    if (process.env.HUB_RACE_ROOM === 'free') return null;
    // One Blender job must fit beside the chats; each heavy job asks again by itself.
    const memory = await run('python3', [join(project, 'agents/with-ram.py'), 'blender', '--check'], 30_000);
    if (memory.code === 75) return 'The PC has not enough free memory. The next chat starts when there is.';
    if (Date.now() - usage.at > 5 * 60_000) {
      const { text } = await run('python3', [join(project, 'agents/runner/usage_guard.py'), 'status', '--agents', 'claude', '--limit', String(usageLimit)], 60_000);
      // Unknown usage does not stop the race: a chat at its limit waits by itself.
      usage = { at: Date.now(), text: /^STOP/m.test(text) ? 'Claude is above ' + usageLimit + '% of its usage limit. The next chat starts when it is lower.' : null };
    }
    return usage.text;
  };
}
