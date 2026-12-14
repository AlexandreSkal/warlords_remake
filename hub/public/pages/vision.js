import { api } from '../api.js';
import { el, link, main } from '../dom.js';
import { asyncPanel } from '../components/panel.js';
import { decisionBody } from './decisions.js';

const sections = [
  ['Pillars', 'vision-pillars', 'vision-pillars', 'Vision and design pillars'],
  ['Core loop', 'core-loop', 'core-loop', 'Core gameplay loop'],
  ['Target match length', 'target-match-length', 'core-loop', 'Core gameplay loop'],
];

export default function render() {
  document.title = 'Vision · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, 'Vision'));
  let request;
  const decisions = () => request ??= api('/api/decisions').catch(error => {
    request = undefined;
    throw error;
  });
  for (const [title, id, guide, guideTitle] of sections) {
    main.append(asyncPanel(title, null, async () => {
      const record = (await decisions()).find(item => item.id === id);
      return el('div', {}, record?.status === 'decided' ? decisionBody(record) : el('p', {}, 'Decision pending.'),
        el('p', {}, link(guideTitle, '/guide/' + guide)),
        el('p', {}, record ? link(record.title, '/design/decisions/' + id)
          : ['Add ', el('code', {}, 'content/design/decisions/' + id + '.md'), ' to the ',
            link('decision log', '/design/decisions'), '.']));
    }, 'Could not load the decision.'));
  }
}
