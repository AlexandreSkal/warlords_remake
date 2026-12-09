import { validateContentDirectory } from './schema/read-content.js';

// Register for GET /api/validate when the v2 loader is wired in T017.
export async function validateRoute(response, contentRoot) {
  const report = await validateContentDirectory(contentRoot);
  response.writeHead(200, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  });
  response.end(JSON.stringify(report));
}
