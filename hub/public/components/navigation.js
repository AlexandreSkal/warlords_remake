import { el, link, main } from '../dom.js';
import { matchRoute } from '../router.js';

export function breadcrumb(pathname, title) {
  const parts = pathname.split('/').filter(Boolean);
  if (!parts.length) return;
  const parents = parts.slice(0, -1).flatMap((part, index) => {
    const href = '/' + parts.slice(0, index + 1).join('/');
    if (href === '/world/maps' || matchRoute(href).id === 'missing') return []; // the maps are listed at /world
    const label = part.replaceAll('-', ' ');
    return el('li', {}, link(label[0].toUpperCase() + label.slice(1), href));
  });
  const current = document.querySelector('#hub-nav a[aria-current]');
  if (current) {
    const trail = [];
    for (let node = current.closest('section'); node; node = node.parentElement.closest('section')) {
      const page = node.querySelector(':scope > .branch a');
      if (page === current) continue;
      const name = node.dataset.label;
      trail.unshift(el('li', {}, page ? link(name, page.pathname) : name));
    }
    if (current.pathname === pathname.replace(/\/$/, '')) {
      parents.length = 0;
      title = current.getAttribute('aria-label') ?? current.textContent;
    } else {
      const ancestors = new Set(trail.map(item => item.querySelector('a')?.pathname));
      for (let i = parents.length - 1; i >= 0; i--) {
        const anchor = parents[i].querySelector('a');
        if (ancestors.has(anchor.pathname)) parents.splice(i, 1);
        else if (anchor.pathname === current.pathname) anchor.textContent = current.getAttribute('aria-label') ?? current.textContent;
      }
    }
    parents.unshift(...trail);
  }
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
