import assert from 'node:assert/strict';
import { test } from 'node:test';
import { matchRoute } from '../public/router.js';

const paths = {
  '/': 'home',
  '/design': 'design',
  '/design/races': 'legacy-races',
  '/design/races/rangers': 'legacy-race',
  '/design/races/rangers/scout': 'legacy-unit',
  '/levels': 'levels',
  '/levels/frontier': 'levels',
  '/models': 'models',
  '/models/rangers': 'models',
  '/models/rangers/scout': 'models',
  '/knowledge': 'knowledge',
  '/knowledge/patrol': 'knowledge',
  '/tasks': 'legacy-tasks',
  '/tasks/T101': 'legacy-tasks',
  '/reference': 'reference',
  '/reference/units': 'reference',
  '/reference/units/0': 'reference',
  '/reference/units/SCTR': 'reference-record',
  '/reference/spells/air/7': 'reference-record',
  '/design/vision': 'vision',
  '/design/decisions': 'decisions',
  '/design/decisions/resources': 'decisions',
  '/races': 'races',
  '/races/rangers': 'race',
  '/races/rangers/units/scout': 'unit',
  '/races/rangers/buildings/hall': 'building',
  '/races/rangers/tech-tree': 'tech-tree',
  '/races/rangers/hero': 'race-hero',
  '/heroes': 'heroes',
  '/heroes/professions/warrior': 'profession',
  '/heroes/classes/warden': 'hero-class',
  '/heroes/abilities/rally': 'ability',
  '/heroes/skills/leadership': 'skill',
  '/heroes/items/compass': 'item',
  '/magic': 'magic',
  '/magic/air': 'school',
  '/magic/air/spells/gust': 'spell',
  '/world': 'world',
  '/world/frontier': 'world',
  '/world/campaign': 'campaign',
  '/world/maps/valley': 'map',
  '/world/frontier/maps/valley': 'map',
  '/world/neutral': 'neutral',
  '/world/neutral/units/wolf': 'neutral',
  '/world/neutral/objects/mine': 'neutral',
  '/systems': 'systems',
  '/systems/economy': 'system',
  '/systems/combat': 'system',
  '/systems/progression': 'system',
  '/production': 'production',
  '/production/tasks': 'tasks',
  '/production/tasks/T101': 'tasks',
  '/production/feedback': 'feedback',
  '/production/playtests': 'playtests',
  '/production/playtests/skirmish': 'playtests',
  '/production/assets': 'assets',
  '/guide': 'guide',
  '/guide/patrol': 'guide',
  '/systems/ai': 'missing',
  '/world/neutral/maps/valley': 'missing',
  '/races/rangers/units/scout/stats': 'missing',
};

test('old and new Hub URLs resolve to page IDs', () => {
  for (const [path, id] of Object.entries(paths)) {
    assert.equal(matchRoute(path).id, id, path);
    assert.equal(matchRoute(path === '/' ? path : path + '/').id, id, path + '/');
  }
});

test('route parameters preserve IDs and the reference index', () => {
  assert.deepEqual(matchRoute('/races/rangers/units/scout').params, ['rangers', 'scout']);
  assert.deepEqual(matchRoute('/reference/units/0').params, ['units', '0']);
  assert.deepEqual(matchRoute('/reference/spells/air/7').params, ['spells', 'air/7']);
});
