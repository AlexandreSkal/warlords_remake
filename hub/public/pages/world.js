import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'World',
    subject: 'world data',
    path: 'content/world/world.json',
    task: 'T021',
  });
}
