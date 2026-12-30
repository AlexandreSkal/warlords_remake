// Claude runs started by the owner from the Hub (T176). Each one is a chat in
// Orca, so it survives a Hub restart and the owner can open it on the phone.
// Only a press of a button starts a run. After "Do the whole race" (T654) the Hub opens the
// chats of that race one after another, until it is done or the owner stops it.
import { execFile } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { access, readFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';
import { conceptOf, levelOf, levelsOf, levelText } from '../public/building-levels.js';
import { acceptedBy, buildPrompt, isOption, isScreen, levelFlows, stages, usable } from './art-flow.js';
import { approveVersion, completeSteps, createArt, listArt, mediaUrl, readArt, requestVersion, setAuto } from './art.js';
import { standardFor, stepProgress } from './art-steps.js';
import { buildAutoPrompt, leftOf } from './auto-run.js';
import { raceItems } from './race-items.js';
import { buildPartPrompt, oneOfMany } from './race-prompts.js';
import { loadReferenceBoard, setRaceAuto } from './race-reference.js';
import { createRaceRuns, parts } from './race-run.js';
import { roomCheck } from './room.js';
import { styleOrders } from './building-styles.js';
import { deviceStore } from './devices.js';
import { loadEffects } from './effects.js';
import { writeJson } from './files.js';
import { loadStandards } from './unit-standard.js';
import { upgradeStage } from './upgrade-publish.js';
import { buildUpgradesPrompt, upgradeRule, upgradesAlong } from './upgrades.js';
import { attackSlot, buildEffectPrompt, buildVfxPrompt, conceptSlot, effectFor, isVfxSlot, vfxOf } from './vfx.js';

const execute = promisify(execFile);
const fileName = 'runs.json';
const kept = 200;
const noteLimit = 4000;
const fail = (status, message) => Object.assign(new Error(message), { status });
const active = run => ['starting', 'working', 'needs-you', 'unknown'].includes(run.state);
// Two tracks of one unit go side by side (T531), except the Unreal part of its effects:
// that one writes the film of the unit too, so it goes `alone`.
const clash = (run, other) => active(run) && run.race === other.race && run.unit === other.unit
  && ((run.track ?? 'art') === other.track || Boolean(run.alone) || other.alone);
// The newest whole-unit concept, approved or not: the owner is choosing here.
function coverOf(art) {
  for (const key of ['concept/character', ...Object.keys(art.slots).filter(isOption)]) {
    const version = usable(art.slots[key]).at(-1);
    const image = version?.files.find(file => file.kind === 'image');
    if (image) return { cover: mediaUrl(art, ...key.split('/'), version.id, image.name), coverHash: image.sha256 };
  }
  return null;
}
const isBuilding = art => art.kind === 'building';
const slotParts = key => ({ stage: key.split('/')[0], slot: key.split('/')[1] });

// Ten at once (owner, 2026-12-24).
export function createRuns({ content, directory, project, voices, pictures, upgrades, limit = Number(process.env.HUB_MAX_RUNS || 10) }) {
  const devices = deviceStore(directory);
  const orca = async (...args) => {
    const bin = process.env.ORCA_BIN || join(homedir(), '.orca/cli/bin/orca');
    try {
      const { stdout } = await execute(bin, [...args, '--json'], { cwd: project, timeout: 60_000, maxBuffer: 16 * 1024 * 1024 });
      const answer = JSON.parse(stdout);
      if (!answer.ok) throw new Error(answer.error?.message ?? 'Orca refused.');
      return answer.result;
    } catch (error) {
      console.error('Orca:', error.message.split('\n').slice(-1)[0].slice(0, 300));
      throw fail(503, 'Orca did not answer. Is it open on the PC?');
    }
  };
  const load = async () => {
    try {
      return JSON.parse(await readFile(join(directory, fileName), 'utf8'));
    } catch (error) {
      if (error.code === 'ENOENT') return [];
      throw error;
    }
  };

  // Every open page asks; Orca is asked at most every 3 seconds.
  let known = { at: 0, agents: null };
  function agents() {
    if (Date.now() - known.at > 3000) {
      known = { at: Date.now(), agents: orca('agent', 'list').then(result => new Map(result.agents.map(agent => [agent.orcaSessionId, agent])), () => null) };
    }
    return known.agents;
  }
  async function list() {
    const runs = await load();
    if (!runs.length) return [];
    const found = await agents();
    return runs.map(run => {
      const agent = found?.get(run.session);
      const state = !found ? 'unknown' : !agent ? (Date.now() - Date.parse(run.started) < 60_000 ? 'starting' : 'closed')
        : { working: 'working', done: 'done', blocked: 'needs-you', waiting: 'needs-you' }[agent.state] ?? 'unknown';
      return { ...run, state, message: agent?.lastAssistantMessage ?? '' };
    });
  }

  let queue = Promise.resolve();
  function serialized(task) {
    const run = queue.then(task);
    queue = run.catch(() => {});
    return run;
  }

  // A building with levels also has the flow of each in `levels` (T372).
  const flow = async (art, standards) => {
    const standard = standardFor(standards ?? await loadStandards(content), art);
    return standard && levelFlows(standard, art);
  };

  const levelFlow = (flows, level) => flows.levels?.find(entry => entry.level === level) ?? (level === 1 ? flows : null);

  // Approves what is waiting in a stage and marks its steps and those before it (T371).
  // The steps of a level above the first are not marked (T372).
  async function accept(art, until, level = 1) {
    const { race, unit } = art;
    const own = levelFlow(await flow(art), level).stages.map(entry => entry.id);
    const before = own.slice(0, own.indexOf(until));
    for (const { key, version } of acceptedBy(before.at(-1), art, level)) {
      art = await approveVersion(content, { race, unit, ...slotParts(key), version });
    }
    return level > 1 ? art : completeSteps(content, { race, unit, through: stages.filter(entry => before.includes(entry.id)).flatMap(entry => entry.steps) });
  }

  // The last look: the owner saw it in the game. Starts no run.
  const finish = ({ race, unit, version, level = 1 }) => serialized(async () => {
    const art = await readArt(content, { race, unit });
    const flows = art && await flow(art);
    if (!flows) throw fail(404, 'No art steps for this unit.');
    const now = levelFlow(flows, level);
    if (!now) throw fail(404, 'This building has no level ' + level + '.');
    known.at = 0;
    if ((await list()).some(run => clash(run, { race, unit, track: 'art', alone: false }))) throw fail(409, 'Claude is already working on ' + art.name + '.');
    const { action } = now;
    if (action.type !== 'finish') throw fail(409, 'The unit moved on. Reload the page.');
    if (action.wait) throw fail(409, action.wait);
    if (version !== action.version) throw fail(409, 'There is a newer version. Reload the page.');
    await accept(art, 'game', level);
    const approved = await approveVersion(content, { race, unit, ...slotParts(action.key), version });
    const { steps } = stages.find(entry => entry.id === 'game');
    return flow(level > 1 ? approved : await completeSteps(content, { race, unit, through: steps }));
  });

  // A broken or missing library only leaves the effects without names.
  const effectsNow = async () => (await loadEffects(content).catch(() => null))?.effects ?? {};

  // What one press on the effects orders, after approving the concept it is made from (T531).
  async function orderVfx(art, { race, unit, vfx, effect: id, version, note }) {
    const effects = await effectsNow();
    const { action, inGame, used } = vfxOf(art, effects);
    if (vfx === 'concept') {
      const again = ['approve', 'launch', 'finish'].includes(action.type);
      if (note && art.slots[conceptSlot]?.versions.length) art = await requestVersion(content, { race, unit, ...slotParts(conceptSlot), note });
      return { art, order: { stage: 'vfx-concept', note, again, used } };
    }
    if (vfx !== 'unreal') throw fail(400, 'Unknown work on the effects.');
    if (id !== undefined) {
      const effect = effectFor(effects, String(id));
      if (!effect) throw fail(400, 'Pick one of the effects that are made.');
      if (!inGame) throw fail(409, art.name + ' is not in Unreal yet.');
      return { art, order: { stage: 'vfx-unreal', effect: { ...effect, id }, note, used } };
    }
    if (!['approve', 'launch'].includes(action.type)) throw fail(409, 'The effect moved on. Reload the page.');
    if (action.wait) throw fail(409, action.wait);
    if (version !== action.version) throw fail(409, 'There is a newer concept. Reload the page.');
    if (action.type === 'approve') art = await approveVersion(content, { race, unit, ...slotParts(conceptSlot), version });
    return { art, order: { stage: 'vfx-unreal', version, note, used } };
  }

  // The owner likes the effect and the new film of the unit. Starts no run (T531).
  const finishVfx = ({ race, unit, version, assembled }) => serialized(async () => {
    let art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit.');
    known.at = 0;
    if ((await list()).some(run => clash(run, { race, unit, track: 'vfx', alone: true }))) throw fail(409, 'Claude is already working on ' + art.name + '.');
    const { action } = vfxOf(art);
    if (action.type !== 'finish') throw fail(409, 'The effect moved on. Reload the page.');
    if (version !== action.version || (assembled ?? null) !== action.assembled) throw fail(409, 'There is a newer version. Reload the page.');
    art = await approveVersion(content, { race, unit, ...slotParts(attackSlot), version });
    if (action.assembled) art = await approveVersion(content, { race, unit, ...slotParts('model/assembled'), version: action.assembled });
    return { vfx: vfxOf(art, await effectsNow()) };
  });

  async function launch(prompt) {
    const result = await orca('agent', 'launch', '--agent', 'claude', '--worktree', 'path:' + project, '--surface', 'chat', '--prompt', prompt);
    known.at = 0;
    const session = result.outcome?.sessionId;
    if (!session) throw fail(503, 'Orca did not open a chat.');
    return session;
  }

  async function keep(fields) {
    const run = { id: randomUUID(), ...fields, started: new Date().toISOString() };
    await writeJson(directory, fileName, [run, ...await load()].slice(0, kept));
    return { ...run, state: 'starting', message: '' };
  }

  // A chat about one effect of the library, from the Effects page (T536).
  const startEffect = ({ redoEffect: id, note: text }) => serialized(async () => {
    const note = typeof text === 'string' ? text.trim() : '';
    const effects = await effectsNow();
    const effect = typeof id === 'string' && Object.hasOwn(effects, id) ? effects[id] : null;
    if (!effect) throw fail(404, 'There is no such effect.');
    if (!note) throw fail(400, 'Say what should change.');
    if (note.length > noteLimit) throw fail(400, 'The note is too long.');
    known.at = 0;
    const runs = await list();
    if (runs.some(run => active(run) && run.effect === id)) throw fail(409, 'Claude is already working on ' + effect.name + '.');
    if (runs.filter(active).length >= limit) throw fail(409, limit + ' runs are open already. Wait for one to finish.');
    const session = await launch(buildEffectPrompt({ ...effect, id }, note));
    return keep({ session, race: null, unit: null, name: 'Effect: ' + effect.name, track: 'effect', effect: id, stage: null, slot: null, redo: true, note });
  });

  // Everything that is left, in one chat; a reviewer agent approves in the place of the owner (T650).
  // It touches all of the unit, so it goes alone.
  async function startAuto(art, flows, note, whole) {
    const { race, unit } = art;
    const left = leftOf(art, flows, await besideOf(art, { effects: await effectsNow() }));
    if (!left) throw fail(409, 'A screen goes one stage at a time.');
    if (!left.length) throw fail(409, 'Everything is done. Ask for a new version on a card.');
    const standard = standardFor(await loadStandards(content), art);
    const { converting, reuse } = stepProgress(standard, art);
    const style = await styleOrders(content, art);
    const prompt = buildAutoPrompt(art, { flows, left, levels: levelsOf(standard, art), style, converting, reuse, note, whole });
    const before = art.auto;
    await setAuto(content, { race, unit, on: true });
    let session;
    try {
      session = await launch(prompt);
    } catch (error) {
      if (!before) await setAuto(content, { race, unit, on: false });
      throw error;
    }
    return keep({ session, race, unit, name: art.name + (style ? ' · ' + style.name : '') + ' · Everything', stage: null, slot: null, auto: true, alone: true, redo: false, note });
  }

  // input: { race, unit, auto: true, note? } does all that is left (T650), { race, unit, upgrades: true, note? } draws the missing pictures of the upgrades (T553),
  // { race, unit, vfx: concept | unreal, effect?, version?, note? }, { race, unit, stage, version?, option?, redo?, note?, level?, to?, versions? } or
  // { race, unit, slot, version?, note }. The run does `level` (1 when it is not given)
  // up to `to`; `versions` has the concept on the screen for each level after the first.
  const start = (input, whole = '') => serialized(async () => {
    const { race, unit, slot, version } = input;
    const note = typeof input.note === 'string' ? input.note.trim() : '';
    if (note.length > noteLimit) throw fail(400, 'The note is too long.');
    let art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit. Create it first.');
    known.at = 0; // What Orca says now, not a moment ago.
    const runs = await list();
    const isUpgrade = input.upgrades === true || Boolean(slot && String(slot).startsWith(upgradeStage + '/'));
    const track = isUpgrade ? 'upgrades' : input.vfx || (slot && isVfxSlot(slot)) ? 'vfx' : 'art';
    const alone = input.auto === true || track === 'vfx' && (slot ? slot !== conceptSlot : input.vfx !== 'concept');
    if (runs.some(run => clash(run, { race, unit, track, alone }))) throw fail(409, 'Claude is already working on ' + art.name + '.');
    if (runs.filter(active).length >= limit) throw fail(409, limit + ' runs are open already. Wait for one to finish.');
    const flows = await flow(art);
    if (!flows) throw fail(409, 'No art steps for this unit.');
    if (input.auto === true) return startAuto(art, flows, note, whole);
    const level = slot ? levelOf(String(slot)) : input.level ?? 1;
    const now = levelFlow(flows, level) ?? (slot ? flows : null);
    if (!now) throw fail(404, 'This building has no level ' + level + '.');
    const { action } = now;
    let along = [];
    let order;
    if (slot) {
      if (!note) throw fail(400, 'Say what should change.');
      const target = { race, unit, ...slotParts(String(slot)) };
      if (!art.slots[slot]) throw fail(404, 'Slot not found.');
      // A second try after Orca did not answer does not write the request twice.
      const written = art.slots[slot].requests.some(entry => !entry.closedBy && entry.note === note && entry.from === (version ?? null));
      if (!written) art = await requestVersion(content, { ...target, note, from: version });
      order = { slot, version, note, ...(isUpgrade ? { upgrades: upgradeRule(art) } : {}) };
    } else if (isUpgrade) {
      const state = await upgrades?.stateOf(art);
      if (!state) throw fail(409, art.name + ' has no upgrades on the cards of the match.');
      if (state.state === 'done') throw fail(409, 'All its pictures are made. Reload the page.');
      order = { state, note };
    } else if (track === 'vfx') {
      if (input.effect !== undefined && runs.some(run => active(run) && run.effect === input.effect)) throw fail(409, 'Claude is working on this effect now.');
      ({ art, order } = await orderVfx(art, { ...input, note }));
    } else if (input.more) {
      // A screen can have one more option at any time (T538).
      if (!isScreen(art)) throw fail(409, 'Only screens take more options.');
      if (!note) throw fail(400, 'Say what the option should be like.');
      order = { stage: 'options', more: true, note };
    } else if (isScreen(art) && input.option && action.type !== 'pick') {
      // Another option takes the place of the design. The design that is there stays as a version.
      const picked = isOption(String(input.option)) && usable(art.slots[input.option]).at(-1);
      if (!picked) throw fail(400, 'Pick one of the options.');
      art = await approveVersion(content, { race, unit, ...slotParts(input.option), version: picked.id });
      const from = input.option + '@' + picked.id;
      art = await requestVersion(content, { race, unit, ...slotParts(conceptOf(1)), note: 'Start again from ' + from + '.' + (note ? ' ' + note : '') });
      order = { stage: 'concept', option: from, note };
    } else if (input.redo) {
      if (input.stage !== action.redo?.stage) throw fail(409, 'The unit moved on. Reload the page.');
      if (!note) throw fail(400, 'Say what should change.');
      if (input.stage === 'concept') art = await requestVersion(content, { race, unit, ...slotParts(conceptOf(level)), note });
      order = { stage: input.stage, redo: true, note };
    } else {
      if (!stages.some(entry => entry.id === input.stage) || input.stage !== action.stage || action.type === 'finish') throw fail(409, 'The unit moved on. Reload the page.');
      if (action.wait) throw fail(409, action.wait);
      const to = input.to ?? level;
      along = (action.along ?? []).filter(entry => entry.level <= to);
      if (to !== (along.at(-1)?.level ?? level)) throw fail(409, 'The levels moved on. Reload the page.');
      // Checked before anything is approved.
      if (along.some(entry => entry.type === 'approve' && input.versions?.[entry.level] !== entry.version)) {
        throw fail(409, 'There is a newer concept. Reload the page.');
      }
      if (action.type === 'pick') {
        const option = action.options.find(entry => entry.key === input.option);
        if (!option || !isOption(option.key)) throw fail(400, 'Pick one of the options.');
        art = await approveVersion(content, { race, unit, ...slotParts(option.key), version: option.version });
        order = { stage: input.stage, option: option.key + '@' + option.version, note };
      } else {
        // The version on the phone's screen, not one that came later.
        if (action.type === 'approve') {
          if (input.version !== action.version) throw fail(409, 'There is a newer concept. Reload the page.');
          art = await approveVersion(content, { race, unit, ...slotParts(action.key), version: action.version });
        }
        order = { stage: input.stage, note };
      }
      for (const { key, version: shown } of along.filter(entry => entry.type === 'approve')) {
        art = await approveVersion(content, { race, unit, ...slotParts(key), version: shown });
      }
      for (const number of [level, ...along.map(entry => entry.level)]) art = await accept(art, input.stage, number);
    }
    const standard = standardFor(await loadStandards(content), art);
    const levels = levelsOf(standard, art);
    const { converting, reuse } = standard ? stepProgress(standard, art) : {};
    const numbers = levels ? [level, ...along.map(entry => entry.level)] : [];
    const style = await styleOrders(content, art);
    // The upgrades of a building are drawn along with its concept (T553).
    if (track === 'art' && isBuilding(art) && order.stage === 'concept' && !order.redo && level === 1 && (await upgrades?.stateOf(art))?.state === 'todo') order.upgrades = upgradesAlong(art);
    const session = await launch(order.state ? buildUpgradesPrompt(art, order.state, note) : track === 'vfx' ? buildVfxPrompt(art, order) : buildPrompt(art, { ...order, level, along: along.map(entry => entry.level), levels, style, converting, reuse }));
    return keep({ session, race, unit, name: art.name + (track === 'vfx' ? ' · VFX' : track === 'upgrades' ? ' · Upgrades' : '') + (style ? ' · ' + style.name : '') + (numbers.length > 1 || level > 1 ? ' · ' + levelText(numbers) : ''),
      ...(numbers.length ? { levels: numbers } : {}), stage: order.stage ?? null, slot: order.slot ?? null,
      ...(track === 'vfx' ? { track, alone } : track === 'upgrades' ? { track } : {}), ...(order.effect ? { effect: order.effect.id } : {}), redo: Boolean(order.redo), note });
  });

  async function find(id) {
    const run = (await load()).find(entry => entry.id === id);
    if (!run) throw fail(404, 'Run not found.');
    return run;
  }

  // The voice goes beside the flow and stops nothing (T267).
  const voiceOf = async (art, loaded) => {
    const voice = await voices?.stateOf(art, loaded);
    return voice ? { voice } : {};
  };

  // So does the picture on the cards of the game (T534).
  const pictureOf = async (art, loaded) => {
    const picture = await pictures?.stateOf(art, loaded);
    return picture ? { picture } : {};
  };

  // And the pictures of its upgrades (T553).
  const upgradesOf = async (art, loaded) => {
    const found = await upgrades?.stateOf(art, loaded);
    return found ? { upgrades: found } : {};
  };

  // Everything that stands beside the stages.
  const besideOf = async (art, { voice, picture, upgrades: grown, effects }) => ({ ...await voiceOf(art, voice), ...await pictureOf(art, picture), ...await upgradesOf(art, grown),
    ...(isScreen(art) ? {} : { vfx: vfxOf(art, effects) }) });
  const whole = async (art, now, loaded) => {
    const beside = await besideOf(art, loaded);
    const left = leftOf(art, now, beside);
    return { ...now, ...beside, ...(left ? { auto: { left } } : {}) };
  };

  // While one chat does everything, the Hub makes nothing of that unit beside it.
  async function free({ race, unit }) {
    const run = (await list()).find(entry => entry.auto && active(entry) && entry.race === race && entry.unit === unit);
    if (run) throw fail(409, 'Claude is doing everything of this unit now.');
  }

  async function units() {
    const found = [];
    const [voice, picture, grown, standards, effects] = await Promise.all([voices?.load(), pictures?.load(), upgrades?.load(), loadStandards(content), effectsNow()]);
    for (const entry of await listArt(content)) {
      const art = entry.error ? null : await readArt(content, entry);
      const now = art && await flow(art, standards);
      if (now) found.push({ race: entry.race, unit: entry.unit, name: entry.name, kind: art.kind ?? 'unit', unitId: art.unitId, style: entry.style, styleName: entry.styleName, ...(coverOf(art) ?? {}), ...await whole(art, now, { voice, picture, upgrades: grown, effects }) });
    }
    return found;
  }

  // A whole race (T654). The parts of it that are of no unit are chats of their own.
  const roots = { content };
  const catalogOf = async race => {
    const found = (await voices?.load())?.races.find(entry => entry.id === race);
    if (!found || race === 'common') throw fail(404, 'There is no such race.');
    return found;
  };
  async function plan(race) {
    const loaded = { effects: await effectsNow() };
    [loaded.voice, loaded.picture, loaded.upgrades] = await Promise.all([voices?.load(), pictures?.load(), upgrades?.load()]);
    const standards = await loadStandards(content);
    return Promise.all((await raceItems(content, await catalogOf(race))).map(async item => {
      const art = item.exists ? await readArt(content, item) : { ...item, slots: {} };
      const flows = await flow(art, standards);
      const left = flows ? (await whole(art, flows, loaded)).auto?.left ?? [] : [];
      return { ...item, left, auto: Boolean(art.auto) };
    }));
  }
  const hasRoom = roomCheck(project);
  const races = createRaceRuns({ directory, plan, runs: list, limit: Number(process.env.HUB_RACE_RUNS || 8),
    board: {
      read: async race => {
        const { board, approved } = await loadReferenceBoard(roots, race);
        const style = await access(join(content, 'art', race, 'style.json')).then(() => true, () => false);
        return { auto: Boolean(board.auto), ready: approved && style, parts: board.parts ?? {} };
      },
      begin: race => setRaceAuto(roots, race, true),
      end: race => setRaceAuto(roots, race, false),
    },
    // Two places stay for what the owner starts by hand.
    room: async () => ((await list()).filter(active).length >= limit - 2 ? 'Other chats take the places. The next one starts when one ends.' : hasRoom()),
    startUnit: async (item, { note, race }) => {
      const { name } = await catalogOf(race ?? item.race);
      const { race: owner, unit, kind, unitId } = item;
      const at = item.exists ? { race: owner, unit } : await createArt(content, { race: owner, unit, name: item.name, kind, unitId }).catch(error => { if (error.existing) return error.existing; throw error; });
      return start({ race: at.race, unit: at.unit, auto: true, note }, oneOfMany(name));
    },
    startPart: (race, part, { note, items }) => serialized(async () => {
      const catalog = await catalogOf(race);
      const open = part === 'final' ? (await plan(race)).map(item => ({ ...item, state: items[item.key]?.state })).filter(({ state }) => state !== 'done') : [];
      const session = await launch(buildPartPrompt(catalog, part, { note, items: open }));
      return keep({ session, race, unit: null, name: catalog.name + ' · ' + parts[part].split(':')[0], track: 'race', part, stage: null, slot: null, redo: false, note });
    }),
    goOn: async run => {
      await orca('agent', 'send', run.session, '--text', 'The Hub: your turn ended, but this work is not finished. Look at the task file and at what is on main, and go on to the end. If nothing more can be done, end it with the last command of your orders and say what is left.');
      known.at = 0;
    } });
  let ticking = false;
  const timer = setInterval(() => {
    if (ticking) return;
    ticking = true;
    races.tick().catch(error => console.error('Races:', error)).finally(() => { ticking = false; });
  }, Number(process.env.HUB_RACE_TICK_MS || 60_000));
  timer.unref();

  // Returns false when the path is not ours.
  return async function runsRoute(request, response, pathname, { body, json }) {
    const { method } = request;
    const reply = /^\/api\/runs\/([0-9a-f-]{36})(\/reply)?$/.exec(pathname);
    const flowPath = /^\/api\/flow(?:\/([a-z0-9-]+)\/([a-z0-9-]+))?$/.exec(pathname);
    const voicePath = /^\/api\/voice\/([a-z0-9-]+)\/([a-z0-9-]+)$/.exec(pathname);
    const picturePath = /^\/api\/picture\/([a-z0-9-]+)\/([a-z0-9-]+)$/.exec(pathname);
    const finishPath = /^\/api\/flow\/([a-z0-9-]+)\/([a-z0-9-]+)\/finish$/.exec(pathname);
    const vfxPath = /^\/api\/vfx\/([a-z0-9-]+)\/([a-z0-9-]+)\/finish$/.exec(pathname);
    const racePath = /^\/api\/race-run(?:\/([a-z0-9-]+))?$/.exec(pathname);
    if (!racePath && !reply && !flowPath && !finishPath && !vfxPath && !voicePath && !picturePath && !['/api/runs', '/api/devices/code', '/api/devices/pair'].includes(pathname)) return false;
    try {
      if (pathname === '/api/devices/code' && method === 'POST') {
        await body(request);
        json(response, 200, devices.createCode(request));
        return true;
      }
      if (pathname === '/api/devices/pair' && method === 'POST') {
        const cookie = await devices.pair((await body(request))?.code, request.headers['user-agent']);
        response.setHeader('Set-Cookie', cookie);
        json(response, 200, { paired: true });
        return true;
      }
      if (flowPath && method === 'GET') {
        if (!flowPath[1]) json(response, 200, await units());
        else {
          const art = await readArt(content, { race: flowPath[1], unit: flowPath[2] });
          const now = art && await flow(art);
          json(response, now ? 200 : 404, now ? await whole(art, now, { effects: await effectsNow() }) : { error: 'No art steps for this unit.' });
        }
        return true;
      }
      if (voicePath && method === 'GET') {
        const art = await readArt(content, { race: voicePath[1], unit: voicePath[2] });
        json(response, art ? 200 : 404, art ? await voices.textsOf(art) : { error: 'No art for this unit.' });
        return true;
      }
      if (racePath && method === 'GET') {
        json(response, 200, racePath[1] ? await races.show((await catalogOf(racePath[1])).id) : await races.all());
        return true;
      }
      const paired = await devices.isPaired(request);
      if (pathname === '/api/runs' && method === 'GET') {
        // What the owner and Claude wrote is for paired devices only.
        const runs = (await list()).map(run => (paired ? run : { ...run, note: '', message: '', session: undefined }));
        json(response, 200, { paired, limit, runs });
        return true;
      }
      if (!paired) throw fail(401, 'This device is not paired with the Hub.');
      if (racePath?.[1] && method === 'POST') {
        const { start: begin, stop, note = '' } = await body(request) ?? {};
        const race = (await catalogOf(racePath[1])).id;
        if (typeof note !== 'string' || note.length > noteLimit) throw fail(400, 'The note is too long.');
        if (Boolean(begin) === Boolean(stop)) throw fail(400, 'Say start or stop.');
        await (begin ? races.start(race, note.trim()) : races.stop(race));
        if (begin) void races.tick().catch(error => console.error('Races:', error));
        json(response, 200, await races.show(race));
      } else if (finishPath && method === 'POST') {
        const { version, level } = await body(request) ?? {};
        json(response, 200, await finish({ race: finishPath[1], unit: finishPath[2], version, level }));
      } else if (vfxPath && method === 'POST') {
        const { version, assembled } = await body(request) ?? {};
        json(response, 200, await finishVfx({ race: vfxPath[1], unit: vfxPath[2], version, assembled }));
      } else if (voicePath && method === 'POST') {
        await body(request);
        await free({ race: voicePath[1], unit: voicePath[2] });
        json(response, 201, await voices.make({ race: voicePath[1], unit: voicePath[2] }));
      } else if (picturePath && method === 'POST') {
        const { view } = await body(request) ?? {};
        await free({ race: picturePath[1], unit: picturePath[2] });
        json(response, 201, await pictures.make({ race: picturePath[1], unit: picturePath[2], view }));
      } else if (pathname === '/api/runs' && method === 'POST') {
        const input = await body(request) ?? {};
        json(response, 201, await ('redoEffect' in input ? startEffect : start)(input));
      }
      else if (reply?.[2] && method === 'POST') {
        const text = String((await body(request))?.text ?? '').trim();
        if (!text || text.length > noteLimit) throw fail(400, 'Write a message.');
        await orca('agent', 'send', (await find(reply[1])).session, '--text', text.replace(/^-/, ' -'));
        known.at = 0;
        json(response, 200, { sent: true });
      } else if (reply && !reply[2] && method === 'GET') {
        const { entries } = await orca('agent', 'read', (await find(reply[1])).session, '--limit', '20');
        json(response, 200, { messages: entries.filter(entry => entry.kind === 'message' && entry.role === 'assistant').slice(-3).map(entry => entry.text) });
      } else json(response, 404, { error: 'Not found' });
    } catch (error) {
      if (!error.status) throw error;
      json(response, error.status, { error: error.message });
    }
    return true;
  };
}
