import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'School',
    subject: 'school data',
    path: 'content/magic/<school>/school.json',
    task: 'T020',
    reference: 'spells',
  });
}
