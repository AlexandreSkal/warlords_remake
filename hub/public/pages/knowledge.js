import { api } from '../api.js';
import { main, el, link, list, empty } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { heading, missing } from '../components/page.js';

export async function renderKnowledge(id) {
  if (!id) {
    const pages = await api('/api/knowledge');
    document.title = 'Game structure · Warlords Hub';
    main.append(el('h1', { class: 'page-heading' }, 'Game structure'));
    const groups = new Map();
    for (const page of pages) {
      if (!groups.has(page.area)) groups.set(page.area, []);
      groups.get(page.area).push(page);
    }
    for (const [area, group] of groups) {
      main.append(el('section', { class: 'panel' }, el('h2', {}, area),
        list(group.map(page => [
          link(page.title, '/knowledge/' + page.id),
          page.status === 'draft' ? el('span', { class: 'draft knowledge-draft' }, 'Draft') : null,
        ]))));
    }
    if (!pages.length) main.append(empty('No knowledge pages yet.'));
    return;
  }

  const response = await fetch('/api/knowledge/' + encodeURIComponent(id));
  if (response.status === 404) return missing('Game structure', '/knowledge');
  const page = await response.json();
  if (!response.ok) throw new Error(page.error);
  const path = 'knowledge/' + page.id + '.md';
  main.append(link('Game structure', '/knowledge'));
  heading(page.title, path);
  if (page.status === 'draft') main.append(el('p', { class: 'draft knowledge-draft' }, 'Draft'));
  const article = el('article', { class: 'markdown' });
  // The server generates this HTML from an allow-list.
  article.innerHTML = page.html;
  const titles = [...article.querySelectorAll('h1[id], h2[id], h3[id], h4[id], h5[id], h6[id]')];
  const toc = [];
  for (const title of titles) {
    const label = title.textContent;
    toc.push(link(label, '#' + title.id));
    const controls = el('div', { class: 'section-heading knowledge-heading' });
    title.before(controls);
    controls.append(title, commentButton(path, title.id, page.title + ' > ' + label));
  }
  if (toc.length) main.append(el('nav', { class: 'panel knowledge-toc', 'aria-label': 'On this page' },
    el('h2', {}, 'On this page'), list(toc)));
  main.append(article);
  if (location.hash) {
    titles.find(title => '#' + title.id === location.hash)?.scrollIntoView();
  }
}
