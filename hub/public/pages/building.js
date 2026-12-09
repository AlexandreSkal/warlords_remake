import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Building',
    subject: 'building data',
    path: 'content/races/<race>/buildings/<building>/building.json',
    task: 'T019',
    reference: 'buildings',
  });
}
