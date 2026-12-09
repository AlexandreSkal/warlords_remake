import { api } from '../api.js';
import { main, cards } from '../dom.js';
import { heading } from '../components/page.js';

export async function renderHome() {
  await api('/api/content');
  heading('Warlords Hub', 'content/');
  main.append(cards([
    { name: 'Game Design', url: '/design' }, { name: 'Level Design', url: '/levels' },
    { name: '3D Models', url: '/models' }, { name: 'Reference: WBC2', url: '/reference' },
    { name: 'Game structure', url: '/knowledge' }, { name: 'Tasks', url: '/tasks' },
  ], item => item.url));
}
