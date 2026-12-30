import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { validateCampaign } from '../server/schema/campaign.js';
import { worldRoute } from '../server/world-route.js';
import { matchRoute } from '../public/routes.js';

const content = new URL('../../content/', import.meta.url);
const province = (id, number, more = {}) => ({ id, number, name: id, realm: 'north', race: 'Humans', owner: null, capital: false,
  tribute: 1, bonus: null, stage: { goal: 'conquer', idea: 'Take the hill.', rules: [], victory: [] },
  climate: 'farm', at: [0.5, 0.5], size: 1, land: [], sea: [], ...more });
const campaign = (...provinces) => ({ format: 'warlords-campaign', version: 1, status: 'proposal', name: 'Etheria',
  goals: { conquer: 'Destroy every enemy' }, realms: [{ id: 'north', race: 'Humans', about: 'Green.' }], provinces });
const good = () => campaign(
  province('siria', 0, { capital: true, owner: 'Humans', land: ['theira'] }),
  province('theira', 1, { land: ['siria'], sea: ['isle'] }),
  province('isle', 100, { sea: ['theira'] }));
const messages = document => validateCampaign(document).map(({ field, message }) => field + ': ' + message);

test('a campaign whose provinces are all joined is accepted', () => {
  assert.deepEqual(messages(good()), []);
});

test('each broken province is named with its fault', () => {
  const broken = (change, expected) => {
    const document = good();
    change(document.provinces, document);
    assert.ok(messages(document).some(message => expected.test(message)), expected + ' not in ' + JSON.stringify(messages(document)));
  };
  broken(rows => { rows[1].id = 'siria'; }, /provinces\.1\.id: .*[Rr]epeated/);
  broken(rows => { rows[1].number = 0; }, /provinces\.1\.number: .*[Rr]epeated/);
  broken(rows => { rows[1].number = 255; }, /provinces\.1\.number/);
  broken(rows => { rows[0].land = []; }, /provinces\.1\.land: theira: siria is not a neighbour of theira/);
  broken(rows => { rows[1].land.push('nowhere'); }, /provinces\.1\.land: theira: .*nowhere/);
  broken(rows => { rows[1].land.push('theira'); }, /provinces\.1\.land: theira: .*itself/);
  broken(rows => { rows[1].sea = []; rows[2].sea = []; }, /provinces\.2: isle: .*reached/);
  broken(rows => { rows[1].stage.idea = ' '; }, /provinces\.1\.stage\.idea/);
  broken(rows => { rows[1].stage.goal = 'dance'; }, /provinces\.1\.stage\.goal: theira: .*dance/);
  broken(rows => { rows[1].realm = 'south'; }, /provinces\.1\.realm/);
  broken(rows => { rows[1].race = 'Elfs'; }, /provinces\.1\.race/);
  broken(rows => { rows[1].owner = 'Humans'; rows[1].capital = true; }, /provinces\.1\.capital: theira: .*siria/);
  broken(rows => { rows[0].owner = null; }, /provinces\.0\.owner/);
  broken(rows => { rows[1].at = [2, 0]; }, /provinces\.1\.at/);
  broken(rows => { rows[1].tribute = -1; }, /provinces\.1\.tribute/);
  broken((rows, document) => { document.format = 'x'; }, /format/);
  broken((rows, document) => { document.provinces = 'x'; }, /provinces/);
  broken(rows => { rows[1] = null; }, /provinces\.1/);
});

test('Etheria has 117 provinces, a capital for each of the 12 civilizations and a stage idea in every province', async () => {
  const etheria = JSON.parse(await readFile(new URL('world/etheria.json', content), 'utf8'));
  assert.deepEqual(messages(etheria), []);
  assert.equal(etheria.provinces.length, 117);
  assert.equal(new Set(etheria.provinces.filter(item => item.capital).map(item => item.owner)).size, 12);
  assert.equal(new Set(etheria.provinces.map(item => item.stage.idea)).size, 117);
});

test('every province of Etheria has a shape, and the borders on land are those of its neighbours', async () => {
  const read = async name => JSON.parse(await readFile(new URL('world/' + name, content), 'utf8'));
  const [{ provinces }, map] = await Promise.all([read('etheria.json'), read('etheria/borders.json')]);
  const byNumber = new Map(provinces.map(item => [item.number, item]));
  assert.deepEqual(Object.keys(map.shapes).map(Number).sort((a, b) => a - b), [...byNumber.keys()].sort((a, b) => a - b));
  const drawn = new Set(map.borders.map(([a, b]) => a + '-' + b));
  const hidden = provinces.flatMap(item => item.land.map(id => provinces.find(other => other.id === id))
    .filter(other => item.number < other.number && !drawn.has(item.number + '-' + other.number)).map(other => item.id + ' ' + other.id));
  assert.ok(hidden.length <= 6, 'neighbours without a border on the picture: ' + hidden.join(', '));
});

test('the campaign and its pictures are served, and nothing else of the folder', async () => {
  const root = new URL('.', content).pathname;
  const ask = async path => {
    const seen = {};
    await worldRoute({ writeHead: (status, headers) => { seen.status = status; seen.type = headers['Content-Type']; }, end: body => { seen.body = body; } },
      path, root, (_, status, body) => { seen.status = status; seen.body = body; });
    return seen;
  };
  const data = await ask('/api/world/provinces');
  assert.equal(data.status, 200);
  assert.equal(data.body.provinces.length, 117);
  assert.equal((await ask('/world-assets/world/etheria/map.jpg')).type, 'image/jpeg');
  assert.equal((await ask('/world-assets/world/etheria/regions.png')).type, 'image/png');
  assert.equal((await ask('/world-assets/world/etheria/borders.json')).type, 'application/json');
  assert.equal((await ask('/world-assets/world/etheria/other.png')).status, 404);
});

test('/world/provinces is a page of its own', () => {
  assert.equal(matchRoute('/world/provinces').id, 'provinces');
  assert.notEqual(matchRoute('/world/provinces/maps/hill').id, 'map');
});
