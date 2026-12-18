import { api } from '../api.js';
import { el, link } from '../dom.js';

// Lists the editable files of one folder with links to their edit form.
export async function contentFileList(folder) {
  const files = await api('/api/content-files?' + new URLSearchParams({ folder }));
  if (!files.length) return null;
  return el('ul', { class: 'content-files' }, files.map(file => el('li', {},
    link(file.name, '/edit/' + folder + '/' + file.id),
    file.status ? ' · ' + file.status : null,
    file.invalid ? el('span', { class: 'field-error' }, ' · fails validation') : null)));
}
