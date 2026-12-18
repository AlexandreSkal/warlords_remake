import { emptyPage } from '../components/empty-page.js';
import { contentFileList } from '../components/content-files.js';
import { heading } from '../components/page.js';
import { el, main } from '../dom.js';

export default async function render() {
  const files = await contentFileList('attributes');
  if (!files) {
    return emptyPage({ title: 'Attributes', subject: 'attributes', path: 'content/attributes/',
      task: 'T100', reference: 'hero-skills' });
  }
  heading('Attributes', 'content/');
  main.append(el('section', { class: 'panel', 'aria-label': 'Attribute files' }, files));
}
