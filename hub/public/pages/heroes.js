import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Heroes',
    subject: 'hero data',
    path: 'content/heroes/',
    task: 'T020',
    reference: 'hero-classes',
  });
}
