// The reference board of a race (T602): content/art/<race>/reference.json has the pictures and pages its look comes from,
// who the people are, and the base prompt every concept and portrait starts with. The owner approves the prompt; the
// approval holds the hash of the text, so any change of it asks again. Pictures stay outside git: extracted/... is the
// data of the games on this machine, media/references/<race>/... is what was added.
import { createHash } from 'node:crypto';
import { mkdir, readFile, realpath, stat, writeFile } from 'node:fs/promises';
import { extname, join, sep } from 'node:path';
import { writeJson } from './files.js';
import { sendFile } from './send.js';

const fail = (status, message) => Object.assign(new Error(message), { status });
const sha = data => createHash('sha256').update(data).digest('hex');
const filled = value => typeof value === 'string' && value.trim() !== '';
const idShape = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const types = { '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.bmp': 'image/bmp' };
const limits = { background: 6000, prompt: 6000, name: 80, group: 40, take: 300 };
export const maxImage = 20 * 1024 * 1024;
const queues = new Map();

const validFile = file => typeof file === 'string' && /^(?:extracted|media\/references)\/[A-Za-z0-9 _./-]+$/.test(file) &&
  !file.split('/').some(part => part === '' || part.startsWith('.')) && Object.hasOwn(types, extname(file));
const https = url => typeof url === 'string' && /^https:\/\//.test(url) && URL.canParse(url);
const each = (list, check) => Array.isArray(list) && list.every(entry => entry && check(entry));

export function validateReference(board, race) {
  if (!board || typeof board !== 'object' || Array.isArray(board)) return ['reference must be an object'];
  const errors = [];
  if (board.format !== 'warlords-race-reference' || board.version !== 1) errors.push('format must be warlords-race-reference version 1');
  if (board.race !== race) errors.push('race must be ' + race);
  for (const field of ['background', 'prompt']) {
    if (typeof board[field] !== 'string' || board[field].length > limits[field]) errors.push(field + ' must be a text of at most ' + limits[field] + ' characters');
  }
  const picture = entry => idShape.test(entry.id ?? '') && filled(entry.name) && validFile(entry.file);
  if (!each(board.images, entry => picture(entry) && filled(entry.group) && typeof entry.take === 'string' && (entry.url === undefined || https(entry.url)))) {
    errors.push('images must be a list of id, group, name, file, take and maybe url');
  }
  if (!each(board.links, entry => filled(entry.name) && filled(entry.take) && https(entry.url))) errors.push('links must be a list of name, take, url (https)');
  if (!each(board.proofs, entry => picture(entry) && filled(entry.prompt))) errors.push('proofs must be a list of id, name, file, prompt (the hash of the text)');
  const ids = [...(Array.isArray(board.images) ? board.images : []), ...(Array.isArray(board.proofs) ? board.proofs : [])].map(entry => entry?.id);
  if (new Set(ids).size !== ids.length) errors.push('the ids of images and proofs must be different');
  return errors;
}

const folder = (content, race) => join(content, 'art', race);
const blank = race => ({ format: 'warlords-race-reference', version: 1, race, background: '', prompt: '', images: [], links: [], proofs: [] });

async function read(content, race) {
  if (!idShape.test(race ?? '')) throw fail(400, 'Unknown race.');
  let text;
  try {
    text = await readFile(join(folder(content, race), 'reference.json'), 'utf8');
  } catch (error) {
    if (error.code === 'ENOENT') return { board: blank(race), hash: null };
    throw error;
  }
  let board;
  try { board = JSON.parse(text); } catch { throw fail(500, 'The reference of this race is not valid JSON.'); }
  const errors = validateReference(board, race);
  if (errors.length) throw fail(500, 'Invalid reference: ' + errors.join('; '));
  return { board, hash: sha(text) };
}

export async function loadReferenceBoard({ content }, race) {
  const { board, hash } = await read(content, race);
  const promptHash = sha(board.prompt);
  return { hash, promptHash, approved: filled(board.prompt) && board.approved?.hash === promptHash,
    board: { ...board, proofs: board.proofs.map(proof => ({ ...proof, old: proof.prompt !== promptHash })) } };
}

// One change at a time for each race; `change` gets the board as it is on disk.
async function update(roots, race, change) {
  const run = (queues.get(race) ?? Promise.resolve()).then(async () => {
    const { board, hash } = await read(roots.content, race);
    const next = await change(board, hash);
    const errors = validateReference(next, race);
    if (errors.length) throw fail(400, errors.join('; '));
    await writeJson(folder(roots.content, race), 'reference.json', next);
  });
  queues.set(race, run.catch(() => {}));
  await run;
  return loadReferenceBoard(roots, race);
}

const sameText = (given, hash) => {
  if ((given ?? null) !== hash) throw fail(409, 'The text changed meanwhile. Reload the page; copy your text first.');
};

export const saveText = (roots, race, { background, prompt, hash: given }) => update(roots, race, (board, hash) => {
  sameText(given, hash);
  if (typeof background !== 'string' || typeof prompt !== 'string') throw fail(400, 'Background and prompt must be texts.');
  return { ...board, background: background.trim(), prompt: prompt.trim() };
});

const pressed = board => { if (!board.auto) throw fail(409, 'The owner did not press "Do the whole race" for this race.'); };

// The reviewer approves only while a run of the whole race lets it, with a reason (T654).
export const approvePrompt = (roots, race, { hash: given, by, reason }) => update(roots, race, (board, hash) => {
  if (by) {
    if (by !== 'reviewer') throw fail(400, 'Only the reviewer approves in the place of the owner.');
    pressed(board);
    if (!filled(reason)) throw fail(400, 'Provide a reason.');
  } else sameText(given, hash);
  if (!filled(board.prompt)) throw fail(400, 'There is no prompt to approve yet.');
  return { ...board, approved: { date: new Date().toISOString().slice(0, 10), hash: sha(board.prompt), ...(by ? { by, reason: reason.trim() } : {}) } };
});

// The permission of the owner for a whole race (T654). A new press asks again for the last look and for what was left.
export const setRaceAuto = (roots, race, on) => update(roots, race, ({ auto, parts, ...board }) => (on
  ? { ...board, auto: { started: new Date().toISOString() }, parts: Object.fromEntries(Object.entries(parts ?? {}).filter(([id, { left }]) => id !== 'final' && !left)) } : { ...board, ...(parts ? { parts } : {}) }));

export const finishPart = (roots, race, part, left = '') => update(roots, race, board => {
  pressed(board);
  if (!['base', 'tech', 'final'].includes(part)) throw fail(400, 'The parts are base, tech and final.');
  return { ...board, parts: { ...board.parts, [part]: { date: new Date().toISOString(), left } } };
});

function extension(data) {
  if (data.subarray(0, 8).equals(Buffer.from('89504e470d0a1a0a', 'hex'))) return '.png';
  if (data.subarray(0, 3).equals(Buffer.from('ffd8ff', 'hex'))) return '.jpg';
  if (data.toString('latin1', 0, 4) === 'RIFF' && data.toString('latin1', 8, 12) === 'WEBP') return '.webp';
  throw fail(415, 'Send a PNG, JPEG or WebP picture.');
}

export async function addImage(roots, race, { name, group, take = '', url, data }) {
  for (const [field, value] of Object.entries({ name, group })) if (!filled(value)) throw fail(400, 'Say the ' + (field === 'group' ? 'game or source' : 'name') + ' of the picture.');
  for (const [field, value] of Object.entries({ name, group, take })) if (value.length > limits[field]) throw fail(400, 'The ' + field + ' is too long.');
  if (url && !https(url)) throw fail(400, 'The page must start with https://');
  const ext = extension(data);
  const print = sha(data).slice(0, 8);
  const id = (name.normalize('NFD').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40).replace(/-$/, '') || 'picture') + '-' + print;
  return update(roots, race, async board => {
    if (board.images.some(entry => entry.id.endsWith('-' + print))) throw fail(409, 'This picture is on the board already.');
    const directory = join(roots.media, 'references', race);
    await mkdir(directory, { recursive: true });
    await writeFile(join(directory, id + ext), data);
    return { ...board, images: [...board.images, { id, group: group.trim(), name: name.trim(), file: 'media/references/' + race + '/' + id + ext, take: take.trim(), ...(url ? { url } : {}) }] };
  });
}

// The file of a picture that is on the board, or null. A link that leaves its folder is refused.
export async function imageFile(roots, race, id) {
  const { board } = await read(roots.content, race);
  const entry = [...board.images, ...board.proofs].find(item => item.id === id);
  if (!entry) return null;
  const [top, ...rest] = entry.file.split('/');
  try {
    const root = await realpath(top === 'media' ? roots.media : roots.reference);
    const file = await realpath(join(root, ...rest));
    return file.startsWith(root + sep) && (await stat(file)).isFile() ? file : null;
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return null;
    throw error;
  }
}

async function received(request) {
  const tooLarge = () => fail(413, 'The picture is too large (20 MB).');
  if (Number(request.headers['content-length']) > maxImage) throw tooLarge();
  const chunks = [];
  let size = 0;
  for await (const chunk of request) {
    size += chunk.length;
    if (size > maxImage) throw tooLarge();
    chunks.push(chunk);
  }
  return Buffer.concat(chunks);
}

export async function raceReferenceRoute(request, response, pathname, searchParams, { body, json, ...roots }) {
  const match = /^\/api\/race-reference\/([^/]+)(?:\/(text|approve|images)(?:\/([^/]+))?)?$/.exec(pathname);
  if (!match) return false;
  const [, race, action, id] = match;
  const get = ['GET', 'HEAD'].includes(request.method);
  try {
    if (get && !action) json(response, 200, await loadReferenceBoard(roots, race));
    else if (get && action === 'images' && id) {
      const file = await imageFile(roots, race, id);
      if (file) await sendFile(response, file, types[extname(file)]);
      else json(response, 404, { error: 'This picture is not on this machine.' });
    } else if (request.method === 'POST' && action === 'images' && !id) {
      if (request.headers['content-type'] !== 'application/octet-stream') throw fail(415, 'Expected a file');
      json(response, 201, await addImage(roots, race, { name: searchParams.get('name') ?? '', group: searchParams.get('group') ?? '',
        take: searchParams.get('take') ?? '', url: searchParams.get('url') || undefined, data: await received(request) }));
    } else if (request.method === 'POST' && ['text', 'approve'].includes(action) && !id) {
      const input = await body(request) ?? {};
      // Who presses in the Hub is the owner, never the reviewer.
      json(response, 200, await (action === 'text' ? saveText(roots, race, input) : approvePrompt(roots, race, { hash: input.hash })));
    } else json(response, 404, { error: 'Not found' });
  } catch (error) {
    if (!error.status) throw error;
    json(response, error.status, { error: error.message });
  }
  return true;
}
