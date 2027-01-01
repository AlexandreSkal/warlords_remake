// Movements of a unit, two versions side by side as the match plays them (T727). Cheap to check: no Unreal, no film.
import { button, el, empty, link, main } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { artUrl, loadArt, mediaUrl } from '../art-data.js';
import { sweep } from '../motion-dust.js';
import { loops, motionClips, motionUrl, pairOf, phaseAt, rateOf, roundAt, strideOf } from '../motion.js';

const speeds = [[1, 'Game speed'], [0.5, 'Half'], [0.25, 'Quarter']];
const views = ['Game', 'Front', 'Side', 'Back', 'Top'];
const pressed = (group, chosen) => group.forEach((node, value) => node.setAttribute('aria-pressed', String(value === chosen)));

async function player(stage, url, name, room, dustSize) {
  const THREE = await import('/vendor/build/three.module.js');
  const { loadModel, mountModel } = await import('../viewer.js');
  const loaded = await loadModel(url, { prefix: '/art-media/' });
  if (!stage.isConnected) return null;
  const [clip] = loaded.animations;
  if (!clip) throw new Error('This file has no movement.');
  stage.replaceChildren();
  const viewer = mountModel(stage, loaded, { label: 'Movement: ' + name, room, reflect: true });
  if (!viewer) throw new Error('WebGL unavailable.');
  const mixer = new THREE.AnimationMixer(loaded.scene);
  const action = mixer.clipAction(clip);
  action.setLoop(THREE.LoopOnce);
  action.clampWhenFinished = true;
  action.play();
  loaded.scene.traverse(node => { node.frustumCulled = false; });
  const floor = new THREE.GridHelper(12, 24, 0x6f8794, 0x33444f);
  viewer.scene.add(floor);
  const dust = dustSize ? await dustOf(loaded.scene, share => { mixer.setTime(Math.min(share, 0.9999) * clip.duration); }, dustSize) : null;
  if (dust) viewer.scene.add(dust.node);
  viewer.preset('Game');
  return { viewer, seconds: clip.duration, dust,
    // share: 0 to 1 of the clip; the ground goes back under a walk, so a foot that slides is seen.
    show(share, stride, moment) {
      action.paused = false;
      mixer.setTime(Math.min(share, 0.9999) * clip.duration);
      floor.position.z = -((share * stride) % 1);
      dust?.show(moment);
      viewer.draw();
    } };
}

// The dust the piece in the hand raises on its way through the clip; its times are shares of the clip until `pace` gives the seconds.
async function dustOf(scene, goTo, size) {
  const { dustNode, pieceOf } = await import('../dust-view.js');
  const piece = pieceOf(scene);
  if (!piece) return null;
  const way = Array.from({ length: 401 }, (_, step) => { goTo(step / 400); return { t: step / 400, ...piece.place() }; });
  const view = dustNode();
  return { node: view.node, show: moment => view.show(moment),
    pace(seconds) { view.set(sweep(way.map(point => ({ ...point, t: point.t * seconds })), size)); } };
}

export default async function render({ race, unit }) {
  const art = await loadArt(race, unit);
  if (!art) return missing('Art pipeline', '/production/art');
  heading(art.name + ': movements');
  main.append(el('p', {}, link('Back to ' + art.name, artUrl(art.race, art.unit))));
  const clips = motionClips(art);
  if (!clips.length) return main.append(empty('No movement with a 3D model yet.'));

  const settings = await fetch('/api/effects/settings').then(response => (response.ok ? response.json() : {})).catch(() => ({}));
  const dustSize = settings.sweeps?.[art.unit] ?? 0;
  let dusty = true;

  const asked = Object.fromEntries(new URLSearchParams(location.search));
  let clip = clips.find(entry => entry.name === asked.clip) ?? clips[0];
  let pair = pairOf(clip, asked);
  let speed = 1;
  let playing = true;
  let time = 0;
  let turn = 0;
  const players = {};

  const time_ = el('input', { type: 'range', min: '0', max: '1000', value: '0', class: 'motion-time', 'aria-label': 'Moment of the movement' });
  const play = button('Pause', () => { playing = !playing; play.textContent = playing ? 'Pause' : 'Play'; });
  const clipButtons = new Map(clips.map(entry => [entry.name, button(entry.name, () => choose(entry), { class: 'quiet' })]));
  const speedButtons = new Map(speeds.map(([value, label]) => [value, button(label, () => { speed = value; pressed(speedButtons, value); }, { class: 'quiet' })]));
  const viewButtons = views.map(view => button(view, () => { for (const entry of Object.values(players)) entry.viewer.preset(view); }, { class: 'quiet' }));
  const dustButton = button('Dust', () => {
    dusty = !dusty;
    dustButton.setAttribute('aria-pressed', String(dusty));
    for (const entry of Object.values(players)) if (entry.dust) entry.dust.node.visible = dusty;
  }, { class: 'quiet', 'aria-pressed': 'true' });
  const sides = Object.fromEntries([['before', 'Before'], ['after', 'After']].map(([id, label]) => {
    const select = el('select', { id: 'motion-' + id });
    const stage = el('div', { class: 'motion-stage' });
    select.addEventListener('change', () => { pair[id] = select.value; void load(); });
    return [id, { select, stage, label, node: el('section', { class: 'motion-side', 'aria-label': label },
      el('h2', {}, el('label', { for: 'motion-' + id }, label)), select, stage) }];
  }));
  const group = (label, nodes) => el('div', { class: 'actions', role: 'group', 'aria-label': label }, nodes);
  main.append(el('div', { class: 'motion-controls' }, group('Movement', [...clipButtons.values()]), play,
    group('Speed', [...speedButtons.values()]), group('View', viewButtons), dustSize ? dustButton : null),
  el('div', { class: 'motion-pair' }, sides.before.node, sides.after.node), time_,
  el('p', { id: 'model-orbit-help', class: 'muted' }, 'Both play in the time they take in the match. Drag to turn, pinch or use the wheel to zoom, or focus one and use the arrow keys.'));
  pressed(speedButtons, speed);

  const lasts = id => players[id].seconds / rateOf(clip, pair[id], players[id].seconds);
  const longest = () => Math.max(...Object.keys(players).map(lasts));
  time_.addEventListener('input', () => {
    playing = false;
    play.textContent = 'Play';
    if (Object.keys(players).length) time = time_.value / 1000 * longest() * 0.9999;
  });

  function choose(entry) {
    clip = entry;
    pair = pairOf(clip);
    void load();
  }

  async function load() {
    const mine = turn += 1;
    history.replaceState(null, '', motionUrl(art, { clip: clip.name, ...pair }));
    pressed(clipButtons, clip.name);
    for (const [id, entry] of Object.entries(players)) { entry.viewer.dispose(); delete players[id]; }
    time = 0;
    await Promise.all(Object.entries(sides).map(async ([id, side]) => {
      side.select.replaceChildren(...clip.versions.map(version => el('option', { value: version.id },
        version.id + (version.id === clip.approved ? ' (approved)' : ''))));
      side.select.value = pair[id];
      side.stage.replaceChildren(el('p', { role: 'status' }, 'Loading…'));
      const version = clip.versions.find(entry => entry.id === pair[id]);
      const file = version.files.find(entry => entry.kind === 'model');
      try {
        const made = await player(side.stage, mediaUrl(art, clip.key, version.id, file.name), side.label,
          (loops(clip.name) ? 1 : 1.35) * (innerWidth < 700 ? 0.75 : 1), loops(clip.name) ? 0 : dustSize); // A blow needs room, a phone has little.
        if (!made) return;
        if (mine !== turn) { made.viewer.dispose(); return; }
        players[id] = made;
        made.dust?.pace(lasts(id));
        if (made.dust) made.dust.node.visible = dusty;
        made.viewer.onMove(() => {
          const other = players[id === 'before' ? 'after' : 'before'];
          if (other && !load.following) { load.following = true; other.viewer.setPose(made.viewer.pose()); load.following = false; }
        });
      } catch (error) {
        if (mine === turn) side.stage.replaceChildren(el('p', { role: 'alert' }, error.message));
      }
    }));
    time = 0;
  }

  let last = performance.now();
  function frame(now) {
    if (!sides.after.stage.isConnected) { // Another page is open.
      for (const entry of Object.values(players)) entry.viewer.dispose();
      return;
    }
    if (playing) time += Math.min(now - last, 100) / 1000 * speed;
    last = now;
    for (const [id, entry] of Object.entries(players)) {
      entry.show(phaseAt(time, lasts(id), loops(clip.name)) / lasts(id), strideOf(clip, pair[id]), roundAt(time, lasts(id)));
    }
    if (playing && Object.keys(players).length) time_.value = String(Math.round(phaseAt(time, longest(), loops(clip.name)) / longest() * 1000));
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  await load();
}
