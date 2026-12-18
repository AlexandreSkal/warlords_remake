// Game > UI > Layout (T117 proposal, T120 Classic UI). The layout is hand-written in content/ui/layout.json:
// one box per region and resolution, plus what each region holds, its keys, the WBC2 and
// AoE2 regions it draws on, and the owner's open questions.
import { readFile, stat } from 'node:fs/promises';
import { join } from 'node:path';

const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const text = value => typeof value === 'string' && value.trim() !== '';
const texts = value => Array.isArray(value) && value.every(text);
const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);

function validBox(box) {
  return Array.isArray(box) && box.length === 4 && box.every(Number.isInteger)
    && box[0] >= 0 && box[1] >= 0 && box[2] > 0 && box[3] > 0;
}

const overlap = ([ax, ay, aw, ah], [bx, by, bw, bh]) => ax < bx + bw && bx < ax + aw && ay < by + bh && by < ay + ah;

function checkReference(value, field, fail) {
  if (value === null) return;
  if (!isObject(value) || !slug.test(value.screen ?? '') || !slug.test(value.region ?? '')) {
    fail(field, 'Expected null or { screen, region }');
  }
}

// Returns [{ field, message }]; an empty list means the layout is valid.
export function validateLayout(layout) {
  const errors = [];
  const fail = (field, message) => errors.push({ field, message });
  if (!isObject(layout)) return [{ field: '', message: 'Expected a layout object' }];
  if (layout.format !== 'warlords-ui-layout') fail('format', 'Expected warlords-ui-layout');
  const resolutions = Array.isArray(layout.resolutions) ? layout.resolutions : [];
  if (!resolutions.length) fail('resolutions', 'Expected at least one resolution');
  resolutions.forEach((screen, index) => {
    if (!isObject(screen) || screen.id !== `${screen.width}x${screen.height}`
      || !Number.isInteger(screen.width) || !Number.isInteger(screen.height)) {
      fail(`resolutions.${index}`, 'Expected { id: "WxH", width, height }');
    }
  });
  if (!Array.isArray(layout.regions) || !layout.regions.length) {
    fail('regions', 'Expected a list of regions');
    return errors;
  }
  const seen = new Set();
  layout.regions.forEach((region, index) => {
    const at = key => `regions.${index}.${key}`;
    if (!isObject(region)) return fail(`regions.${index}`, 'Expected a region');
    if (!slug.test(region.id ?? '') || seen.has(region.id)) fail(at('id'), 'Expected a unique slug');
    seen.add(region.id);
    if (!text(region.name)) fail(at('name'), 'Expected non-empty text');
    if (region.short !== undefined && !text(region.short)) fail(at('short'), 'Expected non-empty text');
    for (const key of ['contents', 'interactions']) {
      if (!texts(region[key]) || !region[key].length) fail(at(key), 'Expected a non-empty list of text');
    }
    if (!texts(region.keys)) fail(at('keys'), 'Expected a list of keys');
    checkReference(region.wbc2, at('wbc2'), fail);
    checkReference(region.aoe2, at('aoe2'), fail);
    if (!isObject(region.compare)) fail(at('compare'), 'Expected a comparison');
    else for (const key of ['current', 'wbc2', 'aoe2', 'why']) {
      if (!text(region.compare[key])) fail(at('compare.' + key), 'Expected non-empty text');
    }
    if (region.states !== undefined) {
      if (!Array.isArray(region.states)) fail(at('states'), 'Expected a list of states');
      else region.states.forEach((state, n) => {
        if (!isObject(state) || !slug.test(state.id ?? '') || !text(state.name) || !texts(state.contents)) {
          fail(at('states.' + n), 'Expected { id, name, contents }');
        }
      });
    }
  });
  for (const screen of resolutions) {
    const placed = [];
    layout.regions.forEach((region, index) => {
      if (!isObject(region)) return;
      const box = isObject(region.boxes) ? region.boxes[screen.id] : undefined;
      const field = `regions.${index}.boxes.${screen.id}`;
      if (box === undefined) return fail(field, `${region.id} has no box at ${screen.id}`);
      if (!validBox(box)) return fail(field, 'Expected [x, y, width, height] in whole pixels');
      if (box[0] + box[2] > screen.width || box[1] + box[3] > screen.height) {
        return fail(field, `${region.id} leaves the ${screen.id} screen`);
      }
      for (const other of placed) {
        if (overlap(other.box, box)) fail(field, `${other.id} and ${region.id} overlap at ${screen.id}`);
      }
      placed.push({ id: region.id, box });
    });
  }
  // The current game's HUD is an inventory: its boxes may overlap (that is a finding), but stay on screen.
  if (layout.current !== undefined) {
    const { screen, regions } = isObject(layout.current) ? layout.current : {};
    if (!isObject(screen) || !Array.isArray(regions)) fail('current', 'Expected { screen, regions }');
    else regions.forEach((item, index) => {
      if (!isObject(item) || !text(item.name) || !validBox(item.box)
        || item.box[0] + item.box[2] > screen.width || item.box[1] + item.box[3] > screen.height) {
        fail(`current.regions.${index}`, 'Expected { name, box } on the current screen');
      }
    });
  }
  // The approved layout (T120) adds its key table and in-game captures.
  if (layout.keyTable !== undefined) {
    if (!Array.isArray(layout.keyTable)) fail('keyTable', 'Expected a list of keys');
    else layout.keyTable.forEach((row, index) => {
      if (!isObject(row) || !text(row.key) || !text(row.action) || !text(row.where)) {
        fail(`keyTable.${index}`, 'Expected { key, action, where }');
      }
    });
  }
  if (layout.screenshots !== undefined) {
    if (!Array.isArray(layout.screenshots)) fail('screenshots', 'Expected a list of screenshots');
    else layout.screenshots.forEach((shot, index) => {
      if (!isObject(shot) || !/^\/ui-assets\/[a-z0-9-]+\.png$/.test(shot.src ?? '') || !text(shot.alt)
        || !Number.isInteger(shot.width) || !Number.isInteger(shot.height)) {
        fail(`screenshots.${index}`, 'Expected { src: /ui-assets/<name>.png, alt, width, height }');
      }
    });
  }
  if (!Array.isArray(layout.questions)) fail('questions', 'Expected a list of questions');
  else layout.questions.forEach((item, index) => {
    if (!isObject(item) || !text(item.question) || !text(item.recommendation)) {
      fail(`questions.${index}`, 'Expected { question, recommendation }');
    }
  });
  return errors;
}

export async function loadLayout(contentRoot) {
  try {
    return JSON.parse(await readFile(join(contentRoot, 'ui', 'layout.json'), 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

async function regionLabels(notesFile) {
  const notes = JSON.parse(await readFile(notesFile, 'utf8'));
  const labels = new Map();
  for (const screen of notes.screens) {
    for (const region of screen.regions) labels.set(screen.id + '/' + region.id, { label: region.label, screenTitle: screen.title });
  }
  return labels;
}

// The page data: the layout with each WBC2 and AoE2 citation resolved to its label and page link.
export async function loadLayoutPage(contentRoot, wbc2Notes, aoe2Notes) {
  const layout = await loadLayout(contentRoot);
  if (!layout) return { layout: null, errors: [] };
  const [wbc2, aoe2] = await Promise.all([regionLabels(wbc2Notes), regionLabels(aoe2Notes)]);
  const cite = (value, labels, page) => value && {
    ...value, ...(labels.get(value.screen + '/' + value.region) ?? { label: value.region, screenTitle: value.screen }),
    href: page + '#screen-' + value.screen,
  };
  return {
    layout: {
      ...layout,
      regions: (layout.regions ?? []).map(region => ({
        ...region, wbc2: cite(region.wbc2, wbc2, '/reference/ui'), aoe2: cite(region.aoe2, aoe2, '/reference/aoe2/ui'),
      })),
    },
    errors: validateLayout(layout),
  };
}

// Serves /ui-assets/<name>.png from content/ui/screenshots only.
export async function serveLayoutAsset(response, pathname, contentRoot, { serve, json }) {
  const name = pathname.slice('/ui-assets/'.length);
  if (!/^[a-z0-9-]+\.png$/.test(name)) return json(response, 404, { error: 'Not found' });
  const file = join(contentRoot, 'ui', 'screenshots', name);
  try {
    if (!(await stat(file)).isFile()) return json(response, 404, { error: 'Not found' });
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return json(response, 404, { error: 'Not found' });
    throw error;
  }
  return serve(response, file, 'image/png');
}
