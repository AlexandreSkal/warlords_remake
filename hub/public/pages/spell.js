import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Spell',
    subject: 'spell data',
    path: 'content/magic/<school>/spells/<spell>/spell.json',
    task: 'T020',
    reference: 'spells',
  });
}
