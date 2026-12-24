// Paired devices (T176). The Hub has no sign-in, and a run can do anything on
// this PC, so only a device the owner paired may start one. A code is made on
// the PC (`node hub/server/pair.js`), works once for ten minutes and lives in
// memory. The device keeps a random token in a cookie; the Hub keeps its hash.
import { createHash, randomBytes, randomInt, timingSafeEqual } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { writeJson } from './files.js';

const cookieName = 'hub_device';
const fileName = 'devices.json';
const lifetime = 10 * 60_000;
const maxTries = 10;
const fail = (status, message) => Object.assign(new Error(message), { status });
const hash = value => createHash('sha256').update(value).digest('hex');

export function deviceStore(directory) {
  let code = null; // { value, expires, tries }
  const load = async () => {
    try {
      return JSON.parse(await readFile(join(directory, fileName), 'utf8'));
    } catch (error) {
      if (error.code === 'ENOENT') return [];
      throw error;
    }
  };
  return {
    // Only a program on this PC, not something a proxy passes on.
    createCode(request) {
      const { remoteAddress } = request.socket;
      const forwarded = Object.keys(request.headers).some(name => name === 'forwarded' || name === 'via' || name.startsWith('x-forwarded'));
      if (!['127.0.0.1', '::1', '::ffff:127.0.0.1'].includes(remoteAddress) || forwarded) {
        throw fail(403, 'Make the code on the PC: node hub/server/pair.js');
      }
      code = { value: String(randomInt(0, 100_000_000)).padStart(8, '0'), expires: Date.now() + lifetime, tries: 0 };
      return { code: code.value, minutes: lifetime / 60_000 };
    },
    async pair(input, userAgent = '') {
      if (code && (code.expires < Date.now() || code.tries >= maxTries)) code = null;
      if (!code) throw fail(409, 'No code is waiting. Make one on the PC: node hub/server/pair.js');
      code.tries += 1;
      const typed = String(input ?? '').replace(/\D/g, '');
      if (typed.length !== code.value.length || !timingSafeEqual(Buffer.from(typed), Buffer.from(code.value))) throw fail(403, 'Wrong code.');
      code = null;
      const token = randomBytes(32).toString('base64url');
      await writeJson(directory, fileName, [...await load(),
        { hash: hash(token), paired: new Date().toISOString(), agent: userAgent.slice(0, 200) }]);
      return cookieName + '=' + token + '; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict';
    },
    async isPaired(request) {
      const token = new RegExp('(?:^|;\\s*)' + cookieName + '=([A-Za-z0-9_-]{43})(?:;|$)').exec(request.headers.cookie ?? '')?.[1];
      return Boolean(token) && (await load()).some(device => device.hash === hash(token));
    },
  };
}
