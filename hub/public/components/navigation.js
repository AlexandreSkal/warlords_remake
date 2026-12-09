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
  const anchor = location.hash && document.getElementById(location.hash.slice(1));
  const destination = anchor && main.contains(anchor) ? anchor : title;
  destination.tabIndex = -1;
  if (document.activeElement === document.body) destination.focus({ preventScroll: destination === title });
}

export function initNavigation(pathname) {
  const activeMenu = [...document.querySelectorAll('.main-nav a')]
    .filter(anchor => pathname === anchor.pathname || pathname.startsWith(anchor.pathname + '/'))
    .sort((a, b) => b.pathname.length - a.pathname.length)[0];
  activeMenu?.setAttribute('aria-current', 'page');
  // Keep the main landmark focusable for the native skip link.
  main.tabIndex = -1;
  document.querySelector('.skip-link')?.addEventListener('click', () => main.focus());
}
