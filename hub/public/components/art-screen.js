import { button, el } from '../dom.js';

// Large views of unit art (T167): a dialog that takes the screen, and panes
// that share its width equally.

const views = ['Front', 'Side', 'Back', '3/4', 'Top'];

// The 3D models open in one dialog. They can turn together, and each one gives
// its WebGL context back when its pane goes away: browsers keep only about 16.
export function modelGroup() {
  const viewers = new Map(); // stage -> viewer
  const together = el('input', { type: 'checkbox', id: 'turn-together', checked: '' });
  const togetherLabel = el('span', { class: 'art-check', hidden: '' }, together, el('label', { for: 'turn-together' }, 'Turn together'));
  const presets = el('span', { class: 'actions', role: 'group', 'aria-label': 'Model controls', hidden: '' },
    views.map(view => button(view, () => { for (const viewer of viewers.values()) viewer.preset(view); }, { class: 'quiet' })));
  let following = false;

  function refresh() {
    for (const [stage, viewer] of viewers) {
      if (stage.isConnected) continue;
      viewer.dispose();
      viewers.delete(stage);
    }
    presets.hidden = !viewers.size;
    togetherLabel.hidden = viewers.size < 2;
  }
  function follow(leader) {
    if (following || !together.checked) return;
    following = true;
    for (const viewer of viewers.values()) if (viewer !== leader) viewer.setPose(leader.pose());
    following = false;
  }
  return {
    controls: [presets, togetherLabel],
    // Call after panes were added, replaced or removed.
    refresh,
    async show(stage, url, name) {
      stage.replaceChildren(el('p', { role: 'status' }, 'Loading the 3D model…'));
      try {
        const { loadModel, mountModel } = await import('../viewer.js');
        const loaded = await loadModel(url, { prefix: '/art-media/' });
        if (!stage.isConnected) return; // Closed or replaced meanwhile.
        stage.replaceChildren();
        const viewer = mountModel(stage, loaded, { label: 'Interactive 3D model: ' + name });
        if (!viewer) throw new Error('WebGL unavailable.');
        const [other] = viewers.values();
        if (other && together.checked) viewer.setPose(other.pose());
        viewer.onMove(() => follow(viewer));
        viewers.set(stage, viewer);
        refresh();
      } catch (error) {
        stage.replaceChildren(el('p', { role: 'alert' }, error.message));
      }
    },
  };
}

// media: { type: 'image' | 'gallery' | 'video' | 'model', url, urls } or
// { text } when there is nothing to show.
export function mediaPane(media, name, group) {
  const stage = el('div', { class: 'art-screen-media' });
  if (media.type === 'image') stage.append(el('img', { src: media.url, alt: name }));
  else if (media.type === 'gallery') {
    stage.classList.add('art-screen-gallery');
    stage.append(...media.urls.map(([view, url]) => el('img', { src: url, alt: name + ' ' + view })));
  } else if (media.type === 'video') {
    const video = el('video', { src: media.url, controls: '', loop: '', muted: '', playsinline: '', preload: 'auto', 'aria-label': name });
    video.muted = true;
    stage.append(video);
  } else if (media.type === 'model') {
    stage.classList.add('art-screen-model');
    // The caller puts the pane in the page first.
    queueMicrotask(() => void group.show(stage, media.url, name));
  } else stage.append(el('p', { class: 'empty' }, media.text));
  return stage;
}

// Opens a dialog over the whole screen. `body` is filled by the caller.
export function openScreen(title, { tools = [], body, group }) {
  const dialog = el('dialog', { class: 'art-screen', 'aria-label': title },
    el('div', { class: 'art-screen-bar' }, el('h2', {}, title), tools, group.controls,
      button('Close', () => dialog.close(), { class: 'quiet art-screen-close' })),
    body,
    el('p', { id: 'model-orbit-help', class: 'muted' }, 'Drag to turn a model, use the wheel to zoom, or focus it and use the arrow keys.'));
  dialog.addEventListener('close', () => {
    dialog.remove();
    group.refresh();
  });
  document.body.append(dialog);
  dialog.showModal();
  return dialog;
}

// The models of one version, large. files: [[name, url], ...]
export function openModels(name, files) {
  const group = modelGroup();
  const body = el('div', { class: 'art-screen-body' });
  const draw = url => {
    body.replaceChildren(mediaPane({ type: 'model', url }, name, group));
    group.refresh();
  };
  const select = el('select', { id: 'model-file' }, files.map(([file, url]) => el('option', { value: url }, file)));
  select.addEventListener('change', () => draw(select.value));
  openScreen('3D view of ' + name, { body, group,
    tools: files.length > 1 ? [el('span', { class: 'art-picker' }, el('label', { for: 'model-file' }, 'File'), select)] : [] });
  draw(files[0][1]);
}
