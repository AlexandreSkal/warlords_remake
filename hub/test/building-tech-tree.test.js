import assert from 'node:assert/strict';
import { test } from 'node:test';
import { deriveTier } from '../server/schema/index.js';
import { buildTechTree } from '../server/tech-tree.js';

test('research and lower building prerequisites contribute to derived tier', () => {
  const buildings = new Map([
    ['hall', { levels: [{ level: 1, requires: ['forge@4'] }, { level: 2 }] }],
    ['forge', { levels: [{ level: 4, research: [{ id: 'steel' }] }] }],
  ]);
  assert.equal(deriveTier(['research:steel', 'hero@12'], undefined, buildings), 4);
  assert.equal(deriveTier([], 'hall@2', buildings), 4);
});

test('a race tree resolves research and hero gates and preserves unresolved requirements', () => {
  const data = {
    races: [
      { id: 'rangers', name: 'Rangers', sharedBuildings: ['hall'] },
      { id: 'pilgrims', name: 'Pilgrims', sharedBuildings: ['hall'] },
      { id: 'others', name: 'Others' },
    ],
    buildings: [
      { id: 'hall', name: 'Hall', levels: [
        { level: 1 }, { level: 3, research: [{ id: 'drills', name: 'Drills' }] },
      ] },
      { id: 'camp', name: 'Camp', race: 'rangers', levels: [{ level: 1 }] },
    ],
    units: [
      { id: 'scout', name: 'Scout', race: 'rangers', producedBy: 'camp@1',
        requires: ['research:drills', 'hero@9', 'missing@2'] },
    ],
  };
  const { nodes } = buildTechTree(data, 'rangers');
  const byId = new Map(nodes.map(node => [node.id, node]));
  assert.deepEqual(byId.get('unit:scout'), {
    id: 'unit:scout', type: 'unit', label: 'Scout', tier: 3, href: '/races/rangers/units/scout',
    requires: ['camp@1', 'research:drills', 'hero@9'], unresolved: ['missing@2'],
  });
  assert.deepEqual(byId.get('research:drills').requires, ['hall@3']);
  assert.deepEqual(byId.get('hall@3').requires, ['hall@1']);
  assert.equal(byId.get('hero@9').type, 'hero');
  assert.equal(byId.get('hall@3').shared, true);
  assert.deepEqual(buildTechTree(data, 'pilgrims').nodes.map(node => node.id), [
    'hall@1', 'hall@3', 'research:drills',
  ]);
  assert.deepEqual(buildTechTree(data, 'others').nodes, []);
});
