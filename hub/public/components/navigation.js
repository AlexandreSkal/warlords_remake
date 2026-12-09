import { el, link, main } from '../dom.js';
import { matchRoute } from '../router.js';

export function breadcrumb(pathname, title) {
  const parts = pathname.split('/').filter(Boolean);
  if (!parts.length) return;
  const parents = parts.slice(0, -1).flatMap((part, index) => {
    const href = '/' + parts.slice(0, index + 1).join('/');
    if (matchRoute(href).id === 'missing') return [];
    const label = part.replaceAll('-', ' ');
    return el('li', {}, link(label[0].toUpperCase() + label.slice(1), href));
  });
  main.prepend(el('nav', { 'aria-label': 'Breadcrumb' }, el('ol', { class: 'breadcrumb' },
    el('li', {}, link('Home', '/')), parents, el('li', { 'aria-current': 'page' }, title))));
}

export function focusPage(pathname) {
  const title = main.querySelector('h1');
  if (!title) return;
  breadcrumb(pathname, title.textContent);
  if (!location.hash) return;
  let fragment = location.hash.slice(1);
  try { fragment = decodeURIComponent(fragment); } catch { /* Keep the original fragment. */ }
  const anchor = document.getElementById(fragment);
  const destination = anchor && main.contains(anchor) ? anchor : title;
  destination.tabIndex = -1;
  if (document.activeElement === document.body) destination.focus({ preventScroll: destination === title });
}
