import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Map',
    subject: 'map data',
    path: 'content/world/maps/<map>/map.json',
    task: 'T021',
  });
}
