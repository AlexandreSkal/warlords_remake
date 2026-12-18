import { readdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import assert from 'node:assert/strict';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

test('Hub icon artwork consists of standalone SVG files with safe drawing elements', () => {
  const root = fileURLToPath(new URL('../public/icons/', import.meta.url));
  const names = 'home game studio models races buildings units tech-tree ui world tasks feedback changes playtests assets guide mechanics balance attributes reference collapse'.split(' ');
  assert.deepEqual(readdirSync(root).sort(), names.map(name => name + '.svg').sort());
  const result = spawnSync(process.platform === 'win32' ? 'python' : 'python3', ['-c', String.raw`
from pathlib import Path
import sys, xml.etree.ElementTree as ET
namespace = '{http://www.w3.org/2000/svg}'
for file in Path(sys.argv[1]).glob('*.svg'):
    data = file.read_text(encoding='utf-8')
    assert '<!' not in data and '<?' not in data, file
    root = ET.fromstring(data)
    assert root.tag == namespace + 'svg' and root.get('id') == 'icon', file
    assert root.get('viewBox') == '0 0 24 24', file
    for node in root.iter():
        assert node.tag in (namespace + 'svg', namespace + 'path'), file
        assert set(node.keys()) <= {'id','viewBox','fill','stroke','stroke-width','stroke-linecap','stroke-linejoin','d'}, file
        assert all('url(' not in value.lower() for value in node.attrib.values()), file
`, root], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr || result.error?.message);
});

test('every static navigation node declares an available icon', () => {
  const shell = fileURLToPath(new URL('../public/index.html', import.meta.url));
  const result = spawnSync(process.platform === 'win32' ? 'python' : 'python3', ['-c', String.raw`
from html.parser import HTMLParser
from pathlib import Path
import sys
class Navigation(HTMLParser):
    in_nav = False
    count = 0
    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'nav' and attrs.get('id') == 'hub-nav':
            self.in_nav = True
        if self.in_nav and tag in ('a', 'button', 'section'):
            icon = attrs.get('data-icon')
            assert icon and (shell.parent / 'icons' / (icon + '.svg')).is_file(), (tag, attrs)
            self.count += 1
    def handle_endtag(self, tag):
        if tag == 'nav':
            self.in_nav = False
shell = Path(sys.argv[1])
nav = Navigation()
nav.feed(shell.read_text(encoding='utf-8'))
assert nav.count > 0
`, shell], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr || result.error?.message);
});
