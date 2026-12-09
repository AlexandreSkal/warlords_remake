import { fileURLToPath } from 'node:url';
import { validateContentDirectory } from './read-content.js';

const root = process.env.HUB_CONTENT_DIR || fileURLToPath(new URL('../../../content/', import.meta.url));
const report = await validateContentDirectory(root);
console.log(JSON.stringify(report, null, 2));
process.exitCode = report.errors.length ? 1 : 0;
