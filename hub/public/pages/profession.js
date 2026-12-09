import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Profession',
    subject: 'profession data',
    path: 'content/heroes/professions/<profession>.json',
    task: 'T020',
    reference: 'hero-classes',
  });
}
