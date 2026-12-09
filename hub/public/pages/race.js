import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Race',
    subject: 'race data',
    path: 'content/races/<race>/race.json',
    task: 'T018',
    reference: 'hero-races',
  });
}
