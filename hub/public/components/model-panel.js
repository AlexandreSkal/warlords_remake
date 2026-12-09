import { button, el, empty, list } from '../dom.js';
import { commentButton } from './comments.js';
import { asyncPanel, section } from './panel.js';

function preview(unit, directory) {
  const image = el('img', { class: 'model-thumbnail', alt: unit.name + ' thumbnail', loading: 'lazy',
    src: '/model-assets/' + directory + 'thumbnail.png' });
  image.addEventListener('error', () => image.replaceWith(empty('Thumbnail unavailable.')));
  return image;
}

function viewerControls(unit, stage, viewer, inline) {
  const actions = el('div', { class: 'actions', role: 'group', 'aria-label': 'Model controls' });
  const dialog = el('dialog', { class: 'model-dialog', 'aria-label': unit.name + ' model' });
  const close = button('Close', () => dialog.close(), { autofocus: '' });
  const expand = button('Expand', () => {
    dialog.append(stage);
    expand.hidden = true;
    dialog.showModal();
  });
  dialog.append(close);
  dialog.addEventListener('close', () => {
    inline.prepend(stage);
    expand.hidden = false;
    expand.focus();
  });
  actions.append(...['Front', 'Side', '3/4', 'Top'].map(view => button(view, () => viewer.preset(view))), expand);
  stage.prepend(actions);
  stage.append(el('p', { id: 'model-orbit-help' }, 'Focus the model and use the arrow keys to orbit.'));
  inline.append(dialog);
}

export function modelPanel(unit, { directory = unit.path.startsWith('races/') ? unit.path.slice(0, -'unit.json'.length) : '',
  comments = true } = {}) {
  if (!unit.model) {
    const panel = section('Model', unit.path, 'model', empty('No model in ' + unit.path + '.'));
    panel.id = 'model';
    panel.setAttribute('aria-label', 'Model');
    return panel;
  }
  const panel = asyncPanel('Model', comments ? commentButton(unit.path, 'model', unit.name + ' model') : null, async () => {
    const { loadModel, mountModel, modelDetails } = await import('../viewer.js');
    const loaded = await loadModel(directory + unit.model);
    const { triangles, clips } = modelDetails(loaded);
    const stage = el('div');
    const inline = el('div', {}, stage);
    const canvas = el('div', { class: 'viewer' });
    const viewer = mountModel(canvas, loaded);
    if (viewer) {
      stage.append(canvas);
      viewerControls(unit, stage, viewer, inline);
    } else {
      stage.append(empty('WebGL unavailable. Showing the thumbnail.'), preview(unit, directory));
    }
    const expected = (unit.animations ?? []).map(clip => typeof clip === 'string' ? clip : clip.name);
    const clipStatuses = [...expected.map(clip => (clips.includes(clip) ? 'found: ' : 'missing: ') + clip),
      ...clips.filter(clip => !expected.includes(clip)).map(clip => 'found: ' + clip)];
    inline.append(el('p', {}, triangles + (triangles === 1 ? ' triangle' : ' triangles')),
      el('h3', {}, 'Animation clips'),
      clipStatuses.length ? list(clipStatuses) : empty('No animation clips specified or found.'));
    return inline;
  }, 'Could not load the model.', { lazy: true });
  panel.id = 'model';
  return panel;
}
