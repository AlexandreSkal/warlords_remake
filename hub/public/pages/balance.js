import { emptyPage } from '../components/empty-page.js';
import { contentFileList } from '../components/content-files.js';
import { heading } from '../components/page.js';
import { el, main } from '../dom.js';

export default async function render() {
  const files = await contentFileList('balance/units');
  if (!files) {
    return emptyPage({ title: 'Balance', subject: 'unit balance sheets', path: 'content/balance/units/',
      task: 'T100', reference: 'units' });
  }
  heading('Balance', 'content/');
  main.append(el('section', { class: 'panel', 'aria-label': 'Unit balance sheets' }, el('h2', {}, 'Units'), files));
}
