import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

test('the complete brand set parses as standalone SVG with accessible names and no active content', () => {
  const root = fileURLToPath(new URL('../public/brand/', import.meta.url));
  const result = spawnSync(process.platform === 'win32' ? 'python' : 'python3', ['-c', String.raw`
from pathlib import Path
import sys, re, xml.etree.ElementTree as ET
root = Path(sys.argv[1])
files = set(root.rglob('*.svg'))
assert all(root / name in files for name in ('logo.svg','mark.svg','favicon.svg')), 'Missing primary artwork'
assert len(list((root / 'variants').glob('*.svg'))) == 3
for file in files:
    svg = ET.parse(file).getroot()
    assert svg.tag == '{http://www.w3.org/2000/svg}svg' and svg.get('role') == 'img', file
    assert len(svg.get('viewBox','').split()) == 4 and svg.findtext('{*}title','').strip(), file
    for node in svg.iter():
        assert node.tag.split('}')[-1] in ('svg','title','g','path','defs','linearGradient','stop','use','circle','rect'), file
        for attr, value in node.attrib.items():
            key = attr.split('}')[-1].lower()
            assert not key.startswith('on') and (key != 'href' or value.startswith('#')), file
            assert not re.search(r'url\((?!#)',value,re.I), file
`, root], { encoding:'utf8' });
  assert.equal(result.status, 0, result.stderr || result.error?.message);
});
