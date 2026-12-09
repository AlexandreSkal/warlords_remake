const main = document.querySelector('#main');

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (typeof value === 'function') node.addEventListener(key, value);
    else node.setAttribute(key, value);
  }
  node.append(...children.flat().filter(child => child != null));
  return node;
}

const link = (label, href) => el('a', { href }, label);
const button = (label, click, attrs = {}) => el('button', { type: 'button', click, ...attrs }, label);
const list = items => el('ul', {}, items.map(item => el('li', {}, item)));

function valueText(value) {
  if (value === null || value === undefined || value === '') return '—';
  return typeof value === 'object' ? JSON.stringify(value) : String(value);
}

function display(value) {
  return typeof value === 'object' && value !== null
    ? el('pre', {}, JSON.stringify(value, null, 2)) : el('span', {}, valueText(value));
}


const empty = text => el('p', { class: 'empty' }, text);

function cards(records, href) {
  return el('div', { class: 'cards' }, records.map(item =>
    el('a', { class: 'card', href: href(item) }, el('strong', {}, item.name),
      item.role && el('span', {}, item.role))));
}


export { main, el, link, button, list, valueText, display, empty, cards };
