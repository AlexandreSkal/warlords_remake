import { api } from '../api.js';
import { el } from '../dom.js';

const normalize = text => text.normalize('NFKD').replace(/\p{Mark}/gu, '').toLowerCase();
const groupLimit = 8;

function matchRank(entry, query) {
  if (entry.normalizedTitle === query || entry.key === query) return 0;
  if (entry.normalizedTitle.startsWith(query) || entry.key.startsWith(query)) return 1;
  return 2;
}

function mountSearch(header) {
  const input = el('input', {
    type: 'text', role: 'combobox', placeholder: 'Search', autocomplete: 'off',
    'aria-label': 'Search the Hub', 'aria-keyshortcuts': '/',
    'aria-autocomplete': 'list', 'aria-controls': 'hub-search-results', 'aria-expanded': 'false',
    style: 'width: 100%',
  });
  const listbox = el('div', {
    id: 'hub-search-results', role: 'listbox', 'aria-label': 'Search results', hidden: '',
    style: 'position: absolute; inset: 100% 0 auto; z-index: 2; max-height: 45vh; overflow: auto; ' +
      'overflow-wrap: anywhere; padding: .5rem; background: var(--surface); border: 1px solid var(--border)',
  });
  const status = el('div', {
    role: 'status', hidden: '',
    style: 'position: absolute; inset: 100% 0 auto; z-index: 2; overflow-wrap: anywhere',
  });
  function announce(message) {
    status.replaceChildren(...(message ? [el('div', {
      style: 'padding: .5rem; background: var(--surface); border: 1px solid var(--border)',
    }, message)] : []));
  }
  const search = el('div', {
    role: 'search', 'aria-label': 'Hub search',
    style: 'position: relative; flex: 1 1 13rem; min-width: 0; max-width: 24rem',
  }, input, listbox, status);
  header.insertBefore(search, header.querySelector('.feedback-controls'));

  let index;
  let pendingIndex;
  let options = [];
  let active = -1;
  let request = 0;

  function close() {
    request++;
    listbox.hidden = true;
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
    announce('');
    options = [];
    active = -1;
  }

  async function showResults() {
    close();
    const terms = normalize(input.value.trim()).split(/\s+/).filter(Boolean);
    if (!terms.length) return;
    const query = terms.join(' ');
    const current = request;
    let entries;
    try {
      if (!index) {
        announce('Loading...');
        pendingIndex ??= api('/api/search-index').then(records => {
          index = records.map(record => {
            const normalizedTitle = normalize(record.title);
            const key = normalize(record.url.split('/').at(-1));
            return { ...record, normalizedTitle, key, searchable: normalizedTitle + ' ' + key };
          });
          return index;
        }).finally(() => { pendingIndex = undefined; });
      }
      entries = index ?? await pendingIndex;
    } catch {
      if (current === request) announce('Could not load search results.');
      return;
    }
    if (current !== request) return;
    announce('');
    const groups = new Map();
    for (const entry of entries) {
      if (!terms.every(term => entry.searchable.includes(term))) continue;
      if (!groups.has(entry.type)) groups.set(entry.type, []);
      groups.get(entry.type).push(entry);
    }
    const reference = groups.get('Reference');
    if (reference) {
      groups.delete('Reference');
      groups.set('Reference', reference);
    }
    listbox.replaceChildren(...Array.from(groups, ([type, records]) =>
      el('div', { role: 'group', 'aria-label': type },
        el('strong', { 'aria-hidden': 'true' }, type),
        records.sort((a, b) => matchRank(a, query) - matchRank(b, query))
          .slice(0, groupLimit).map(({ title, url }) => {
            const option = el('a', {
              href: url, role: 'option', id: 'hub-search-option-' + options.length, tabindex: '-1',
              'aria-selected': 'false', style: 'display: block; padding: .25rem .5rem; outline-offset: -2px',
            }, title);
            options.push(option);
            return option;
          }),
        records.length > groupLimit ? el('div', {}, (records.length - groupLimit) + ' more') : null)));
    listbox.hidden = options.length === 0;
    input.setAttribute('aria-expanded', String(!listbox.hidden));
    if (!options.length) announce('No results');
  }

  function move(step) {
    const previous = options[active];
    previous?.setAttribute('aria-selected', 'false');
    previous?.style.removeProperty('background');
    previous?.style.removeProperty('outline');
    active = active < 0 && step < 0 ? options.length - 1 : (active + step + options.length) % options.length;
    const option = options[active];
    option.setAttribute('aria-selected', 'true');
    option.style.background = 'var(--border)';
    option.style.outline = '2px solid currentColor';
    input.setAttribute('aria-activedescendant', option.id);
    option.scrollIntoView({ block: 'nearest' });
  }

  input.addEventListener('input', showResults);
  input.addEventListener('focus', () => {
    status.hidden = false;
    void showResults();
  });
  input.addEventListener('blur', () => {
    close();
    status.hidden = true;
  });
  listbox.addEventListener('mousedown', event => event.preventDefault());
  input.addEventListener('keydown', event => {
    if (event.isComposing) return;
    if (event.key === 'Escape') {
      close();
    } else if (options.length && ['ArrowDown', 'ArrowUp'].includes(event.key)) {
      event.preventDefault();
      move(event.key === 'ArrowDown' ? 1 : -1);
    } else if (event.key === 'Enter' && active !== -1) {
      event.preventDefault();
      options[active].click();
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key !== '/' || event.defaultPrevented || event.isComposing ||
        event.ctrlKey || event.metaKey || event.altKey || document.querySelector('dialog[open]') ||
        event.target.isContentEditable || event.target.closest?.('input, textarea, select')) return;
    event.preventDefault();
    input.focus();
  });
}

const header = document.querySelector('body > header');
if (header) mountSearch(header);
