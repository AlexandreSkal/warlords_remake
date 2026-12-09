import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Ability',
    subject: 'ability data',
    path: 'content/heroes/abilities/<ability>.json',
    task: 'T020',
    reference: 'hero-abilities',
  });
}
