import { api } from '../api.js';
import { el, main } from '../dom.js';
import { matchRoute } from '../router.js';

const rootFor = {
  knowledge: '/guide', 'legacy-tasks': '/production/tasks', levels: '/world',
  models: '/production/assets', design: '/design/vision',
};

export function initNavigation(pathname) {
  const nav = document.querySelector('#hub-nav');
  const toggle = document.querySelector('#menu-toggle');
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

  const route = matchRoute(pathname).id;
  const activePath = rootFor[route] ?? pathname;
  const links = [...nav.querySelectorAll('a')];
  const current = links.filter(a => activePath === a.pathname || activePath.startsWith(a.pathname + '/'))
    .sort((a, b) => b.pathname.length - a.pathname.length)[0];
  current?.setAttribute('aria-current', 'page');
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
    races: data.races.length, worlds: data.worlds.length,
    models: data.units.filter(unit => unit.model).length,
  })).catch(() => {});
  void api('/api/navigation').then(showCounts).catch(() => {});
  for (const [key, endpoint] of Object.entries({ tasks: 'tasks', guide: 'knowledge', feedback: 'feedback' })) {
    void api('/api/' + endpoint).then(items => showCounts({ [key]: items.length })).catch(() => {});
  }
}
