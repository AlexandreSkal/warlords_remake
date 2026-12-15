import { announce, refreshFeedback } from './components/comments.js';
import { focusPage } from './components/navigation.js';
import { initNavigation } from './components/nav.js';
import { missing } from './components/page.js';
import { el, empty, main } from './dom.js';
import { matchRoute } from './router.js';

async function openPage() {
  const { pathname } = location;
  const { id, params } = matchRoute(pathname);
  const navigation = initNavigation(pathname);
  refreshFeedback().catch(error => announce(error.message));
  try {
    const render = id === 'missing' ? () => missing() : (await import('./pages/' + id + '.js')).default;
    const roster = id === 'tech-tree' && await navigation;
    if (roster && roster.designRaceIds && !roster.designRaceIds.includes(params.race)) {
      const race = roster.races.find(item => item.id === params.race);
      if (race) {
        document.title = race.name + ' tech tree';
        main.append(el('h1', {}, document.title), empty('No technology tiers recorded yet.'));
      } else missing('Races', '/races');
    } else await render(params);
  } catch (error) {
    main.replaceChildren(el('h1', {}, 'Unable to open page'), empty(error.message));
  }
  if (id === 'home') main.querySelector('[aria-labelledby="what-moved"] a[href="/design/vision"]')?.closest('li')?.remove();
  await navigation;
  focusPage(pathname);
}

void openPage();
