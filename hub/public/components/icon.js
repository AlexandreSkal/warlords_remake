const namespace = 'http://www.w3.org/2000/svg';

export function icon(name) {
  const svg = document.createElementNS(namespace, 'svg');
  svg.setAttribute('class', 'hub-icon');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const drawing = document.createElementNS(namespace, 'use');
  drawing.setAttribute('href', '/icons/' + name + '.svg#icon');
  svg.append(drawing);
  return svg;
}
