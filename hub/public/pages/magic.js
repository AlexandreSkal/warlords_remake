import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Magic',
    subject: 'magic data',
    path: 'content/systems/magic.json',
    task: 'T020',
    reference: 'spells',
  });
}
