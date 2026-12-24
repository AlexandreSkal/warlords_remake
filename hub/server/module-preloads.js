// The page scripts import each other, so a phone would find them one round trip
// at a time. The page names them all up front (T174).
import { readFileSync } from 'node:fs';
import { join, posix } from 'node:path';

export function modulePreloads(publicRoot, assets) {
  const imports = new Map();
  function importsOf(url) {
    if (!imports.has(url)) {
      const source = readFileSync(join(publicRoot, url), 'utf8');
      const found = [...source.matchAll(/^\s*(?:import|export)\b[^'";]*?from\s*'([^']+)'|^import\s*'([^']+)'/gm)]
        .map(match => posix.resolve(posix.dirname(url), match[1] ?? match[2]));
      imports.set(url, found.filter(target => !target.startsWith('/vendor/') && assets.has(target)));
    }
    return imports.get(url);
  }
  const links = new Map();
  return id => {
    if (!links.has(id)) {
      const page = '/pages/' + id + '.js';
      const urls = new Set(['/bootstrap.js', '/components/search.js', page].filter(url => assets.has(url)));
      for (const url of urls) for (const target of importsOf(url)) urls.add(target);
      links.set(id, [...urls].map(url => '<link rel="modulepreload" href="' + url + '">').join('\n'));
    }
    return links.get(id);
  };
}
