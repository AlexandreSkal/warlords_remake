import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Hero class',
    subject: 'hero class data',
    path: 'content/heroes/classes/<class>/class.json',
    task: 'T020',
    reference: 'hero-classes',
  });
}
