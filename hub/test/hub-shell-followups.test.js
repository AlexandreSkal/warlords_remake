import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as update from '../server/update-hook.js';

test('Update selects the oldest twenty eligible comments and counts the rest', () => {
  const make = (id, path, status = 'pending', unresolved = false) => ({
    id: String(id).padStart(2, '0'), status, createdAt: '2026-12-09', target: { path, unresolved },
  });
  const unit = 'races/rangers/units/scout/unit.json';
  const legacy = 'races/rangers.json';
  const comments = Array.from({ length: 20 }, (_, index) => make(21 - index, unit));
  comments.push(make(1, legacy), make(0, unit, 'done'), make(0, unit, 'pending', true),
    make(0, 'races/unknown.json'), make(0, 'knowledge/patrol.md'));
  const { batch, deferredCount } = update.selectUpdateBatch(comments, [legacy]);
  assert.deepEqual(batch.map(comment => Number(comment.id)), Array.from({ length: 20 }, (_, index) => index + 1));
  assert.equal(deferredCount, 1);
});
