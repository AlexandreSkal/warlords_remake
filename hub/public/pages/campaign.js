import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'World map',
    subject: 'world map data',
    path: 'content/world/world.json',
    task: 'T021',
  });
}
