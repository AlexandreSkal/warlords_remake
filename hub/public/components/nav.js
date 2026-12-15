import { icon } from './icon.js';
import { api } from '../api.js';
import { el, main } from '../dom.js';
import { matchRoute } from '../router.js';

const rootFor = {
  knowledge: '/guide', 'legacy-tasks': '/production/tasks', levels: '/world',
  models: '/production/assets', design: '/design/vision',
};

export async function initNavigation(pathname) {
  const nav = document.querySelector('#hub-nav');
  const toggle = document.querySelector('#menu-toggle');
  toggle.prepend(icon('collapse'));
  toggle.addEventListener('click', () => {
    const open = nav.toggleAttribute('data-open');
    toggle.setAttribute('aria-expanded', String(open));
  });
  nav.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav.hasAttribute('data-open')) {
      nav.removeAttribute('data-open');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.focus();
    }
  });

  const data = await api('/api/navigation').catch(() => ({ races: [] }));
  const races = nav.querySelector('[data-label="Races"]');
  for (const { id, name } of data.races) {
    const href = '/races/' + id;
    races.append(el('section', { 'data-label': name, 'data-icon': 'races' },
      el('a', { href, 'data-icon': 'races' }, name), el('a', { href: href + '/buildings', 'data-icon': 'buildings' }, 'Buildings'),
      el('a', { href: href + '/units', 'data-icon': 'units' }, 'Units'), el('a', { href: href + '/tech-tree', 'data-icon': 'tech-tree' }, 'Tech tree')));
  }
  const route = matchRoute(pathname).id;
  const activePath = rootFor[route] ?? pathname;
  const links = [...nav.querySelectorAll('a')];
  const current = links.filter(a => activePath === a.pathname || activePath.startsWith(a.pathname + '/'))
    .sort((a, b) => b.pathname.length - a.pathname.length)[0];
  current?.setAttribute('aria-current', 'page');
  const key = 'hub.openBranches';
  let open = new Set(['Game', 'Studio', '3D Models']);
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (Array.isArray(saved)) open = new Set(saved);
  } catch { /* Storage may be unavailable. */ }
  function save() {
    try { localStorage.setItem(key, JSON.stringify([...open])); } catch { /* Session only. */ }
  }
  const branches = [...nav.querySelectorAll('section')].map(section => {
    const label = section.dataset.label;
    const anchor = section.querySelector(':scope > a:first-child');
    const page = anchor && (section === races || section.parentElement.closest('section') === races) ? anchor : null;
    const id = page?.pathname ?? label;
    if (current && current !== page && section.contains(current)) open.add(id);
    const control = el('button', { 'aria-label': page ? 'Toggle ' + label : label }, page ? icon('collapse') : [icon(section.dataset.icon), label]);
    page?.remove();
    const children = el('div', { class: 'branches' }, [...section.children]);
    section.replaceChildren(el('div', { class: 'branch' }, control, page), children);
    function sync() {
      control.setAttribute('aria-expanded', String(open.has(id)));
      children.hidden = !open.has(id);
    }
    control.addEventListener('click', () => {
      if (open.has(id)) open.delete(id);
      else open.add(id);
      sync();
      save();
    });
    sync();
    return sync;
  });
  for (const link of links) link.prepend(icon(link.dataset.icon));
  const collapse = nav.querySelector('#collapse-all');
  collapse.prepend(icon(collapse.dataset.icon));
  collapse.addEventListener('click', () => {
    open.clear();
    branches.forEach(sync => sync());
    save();
  });
  main.tabIndex = -1;
  document.querySelector('.skip-link').addEventListener('click', () => main.focus());

  function showCounts(counts) {
    for (const a of links) {
      if (!Object.hasOwn(counts, a.dataset.count)) continue;
      const count = counts[a.dataset.count];
      a.setAttribute('aria-label', a.textContent.trim());
      a.setAttribute('aria-description', count ? String(count) + ' items' : 'Empty');
      a.append(el('span', { class: 'nav-count', 'aria-hidden': 'true' }, ' (' + (count || 'empty') + ')'));
    }
  }
  void api('/api/content').then(data => showCounts({
    worlds: data.worlds.length,
    models: data.units.filter(unit => unit.model).length,
  })).catch(() => {});
  showCounts({ ...data, races: data.races.length });
  for (const [key, endpoint] of Object.entries({ tasks: 'tasks', guide: 'knowledge', feedback: 'feedback' })) {
    void api('/api/' + endpoint).then(items => showCounts({ [key]: items.length })).catch(() => {});
  }
  return data;
}
