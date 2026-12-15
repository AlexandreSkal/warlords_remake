import { readdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import assert from 'node:assert/strict';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

test('Hub icon artwork consists of standalone SVG files with safe drawing elements', () => {
  const root = fileURLToPath(new URL('../public/icons/', import.meta.url));
  const names = 'home game studio models races buildings units tech-tree ui world tasks feedback playtests assets guide systems reference collapse'.split(' ');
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
