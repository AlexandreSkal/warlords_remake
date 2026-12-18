import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadKnowledgeIndex } from '../server/files.js';

test('the Guide index exposes declared system links alongside existing articles', async () => {
  const root = fileURLToPath(new URL('../e2e/fixtures/content/knowledge/', import.meta.url));
  const pages = await loadKnowledgeIndex(root);
  assert.deepEqual(pages.find(page => page.id === 'combat-positioning').sections, ['/mechanics/combat']);
  assert.equal(Object.hasOwn(pages.find(page => page.id === 'patrol-rules'), 'sections'), false);
});
