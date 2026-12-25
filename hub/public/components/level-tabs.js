import { button, el } from '../dom.js';

const state = ({ action, stages }) => (action.type === 'end' ? 'Done' : stages.find(stage => stage.state === 'now')?.name ?? '');

// Which level of a building the art page shows, and the stage each one is at (T372).
export const levelTabs = (levels, current, open) => el('nav', { class: 'level-tabs', 'aria-label': 'Level' },
  levels.map(flow => button([el('strong', {}, 'Level ' + flow.level), ' ', el('small', {}, state(flow))], () => open(flow.level),
    { class: 'quiet', ...(flow.level === current ? { 'aria-current': 'true' } : {}) })));
