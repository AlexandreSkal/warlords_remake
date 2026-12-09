import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Race hero',
    subject: 'race hero data',
    path: 'content/races/<race>/hero.json',
    task: 'T020',
    reference: 'hero-races',
  });
}
