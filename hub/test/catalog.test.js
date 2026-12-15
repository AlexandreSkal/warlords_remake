import test from 'node:test';
import assert from 'node:assert/strict';

test('Minotaurs share upgraded Eyrie training and report unresolved recruits', async () => {
  const { catalog } = await import('../server/catalog.js');
  const trees = [{race:'Minotaurs', buildings:[{code:'BAE0',tier:'2'}]}];
  const buildings = [0,1,2].map(level => ({name:'Eyrie', code:'BAE'+level, level,
    upgrade_chain:true, races:['Minotaurs'], produces:['Firebat','Harpy','Dragon','Unknown'].slice(0,level+2)}));
  const units = ['Firebat','Harpy','Dragon'].map((name,i) => ({name,code:'U'+i,races:['Daemons']}));
  const { races, warnings } = catalog(trees, buildings, units);
  assert.equal(races[0].buildings.length, 1);
  assert.equal(races[0].buildings[0].levels.length, 3);
  assert.deepEqual(races[0].units.map(unit => unit.trainedAt), [['bae0'],['bae0'],['bae0']]);
  assert.match(warnings[0].message, /Minotaurs.*Eyrie.*Unknown/);
});
