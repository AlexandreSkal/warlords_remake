import test from 'node:test';
import assert from 'node:assert/strict';
import { validateContent } from '../server/schema/index.js';

test('HUD records require matching IDs, valid areas and descriptive fields', () => {
  const path = 'ui/minimap.json';
  const valid = {id:'minimap', name:'Minimap', area:'corner-top-left', purpose:'Overview', notes:'Draft', draft:true};
  for (const [field,value] of Object.entries({id:'other', name:'', area:'center', purpose:4, notes:null, wbc2:[], draft:'yes'})) {
    const report = validateContent({[path]:{...valid,[field]:value}});
    assert.ok(report.errors.some(error => error.path === path + '#' + field), field);
  }
  assert.deepEqual(validateContent({[path]:valid}).errors, []);
});
