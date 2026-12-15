import { hostname, networkInterfaces } from 'node:os';

const machine = hostname();
const names = new Set(['localhost', '127.0.0.1', machine, machine + '.local',
  ...(process.env.HUB_ALLOWED_HOSTS ?? '').split(',').map(name => name.trim()).filter(Boolean),
].map(name => name.toLowerCase()));

export function rejectUnlistedHost(request, response, json) {
  const hosts = request.headersDistinct.host;
  const match = hosts?.length === 1 && /^([a-z0-9._-]+)(?::([0-9]{1,5}))?$/i.exec(hosts[0]);
  if (match && (match[2] === undefined || Number(match[2]) <= 65535)) {
    const name = match[1].toLowerCase();
    if (names.has(name) || Object.values(networkInterfaces()).flat().some(({ family, internal, address }) =>
      family === 'IPv4' && !internal && address === name)) return false;
  }
  json(response, 421, { error: 'Host is not allowed.' });
  return true;
}
