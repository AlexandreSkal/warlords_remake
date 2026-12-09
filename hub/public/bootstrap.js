import { announce, refreshFeedback } from './components/comments.js';
import { focusPage, initNavigation } from './components/navigation.js';
import { missing } from './components/page.js';
import { el, empty, main } from './dom.js';
import { renderDesign } from './pages/design.js';
import { renderHome } from './pages/home.js';
import { renderKnowledge } from './pages/knowledge.js';
import { renderLevels } from './pages/levels.js';
import { renderModels } from './pages/models.js';
import { renderReference } from './pages/reference.js';
import { initTasks } from './pages/tasks.js';
import { matchRoute } from './router.js';

const legacyPages = new Map([
  ['home', renderHome],
  ['design', renderDesign],
  ['legacy-races', () => renderDesign('races')],
  ['legacy-race', (...params) => renderDesign('races', ...params)],
  ['legacy-unit', (...params) => renderDesign('races', ...params)],
  ['levels', renderLevels],
  ['models', renderModels],
  ['knowledge', renderKnowledge],
  ['reference', renderReference],
  ['legacy-tasks', initTasks],
  ['missing', () => location.pathname.startsWith('/knowledge/')
    ? missing('Game structure', '/knowledge') : missing()],
]);

async function openPage() {
  const { pathname } = location;
  const { id, params } = matchRoute(pathname);
  initNavigation(pathname);
  refreshFeedback().catch(error => announce(error.message));
  try {
    const render = legacyPages.get(id) ?? (await import('./pages/' + id + '.js')).default;
    await render(...params);
  } catch (error) {
    main.replaceChildren(el('h1', {}, 'Unable to open page'), empty(error.message));
  }
  focusPage(pathname);
}

void openPage();
