import { readFile } from 'node:fs/promises';
import { isAbsolute, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { validateEditable } from '../../public/editable.js';
import { validateContentDirectory } from './read-content.js';

const root = resolve(process.env.HUB_CONTENT_DIR || fileURLToPath(new URL('../../../content/', import.meta.url)));

// With file arguments, check only those editable files (for agents after an
// edit). Without arguments, check the whole content folder.
async function validateFiles(paths) {
  const errors = [];
  let validatedFiles = 0;
  for (const argument of paths) {
    const path = relative(root, resolve(argument)).split(sep).join('/');
    if (!path || path.startsWith('../') || path === '..' || isAbsolute(path)) {
      errors.push({ path: argument, message: 'File is outside the content folder ' + root });
      continue;
    }
    let data;
    try {
      data = JSON.parse((await readFile(resolve(root, path), 'utf8')).replace(/^﻿/, ''));
    } catch (error) {
      errors.push({ path, message: error instanceof SyntaxError ? 'Invalid JSON' : 'Cannot read content file' });
      continue;
    }
    validatedFiles++;
    errors.push(...validateEditable(path, data)
      .map(({ field, message }) => ({ path: field ? path + '#' + field : path, message })));
  }
  return { errors, warnings: [], validatedFiles };
}

const files = process.argv.slice(2);
const report = files.length ? await validateFiles(files) : await validateContentDirectory(root);
console.log(JSON.stringify(report, null, 2));
process.exitCode = report.errors.length ? 1 : 0;
