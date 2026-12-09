import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Unit',
    subject: 'unit data',
    path: 'content/races/<race>/units/<unit>/unit.json',
    task: 'T018',
    reference: 'units',
  });
}
