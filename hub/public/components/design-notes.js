import { api } from '../api.js';
import { el, empty, link } from '../dom.js';
import { asyncPanel } from './panel.js';

const excerptHeadings = new Set(['section-summary', 'section-open-questions', 'section-open-questions-for-warlords']);

function guideExcerpt(html, href) {
  const template = document.createElement('template');
  template.innerHTML = html; // Sanitized by the Guide Markdown renderer.
  const excerpt = document.createDocumentFragment();
  let excerptLevel = 0;
  for (const node of [...template.content.children]) {
    const level = /^H[1-6]$/.test(node.tagName) ? Number(node.tagName[1]) : 0;
    if (excerptHeadings.has(node.id)) excerptLevel = level;
    else if (level && level <= excerptLevel) excerptLevel = 0;
    if (excerptLevel) {
      node.removeAttribute('id');
      excerpt.append(node);
    }
  }
  for (const anchor of excerpt.querySelectorAll('a[href^="#"]')) {
    anchor.setAttribute('href', href + anchor.getAttribute('href'));
  }
  return excerpt;
}

export function designNotes(section, primaryArticle) {
  return asyncPanel('Design notes', null, async () => {
    const index = await api('/api/knowledge');
    // Articles written before T100 may still declare the old /systems/ paths.
    const declares = sections => sections?.some(item => item.replace(/^\/systems\//, '/mechanics/') === section);
    const articles = index.filter(({ id, sections }) => id === primaryArticle || declares(sections));
    if (!articles.length) return empty('No related Guide articles.');
    const notes = await Promise.all(articles.map(async ({ id, title }) => {
      const href = '/guide/' + id;
      const { html } = await api('/api/knowledge/' + id);
      return el('article', {}, el('h3', {}, link(title, href)), guideExcerpt(html, href));
    }));
    return el('div', {}, notes);
  }, 'Could not load design notes.');
}
