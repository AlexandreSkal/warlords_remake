import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Tech tree',
    subject: 'tech tree data',
    path: 'content/races/<race>/buildings/',
    task: 'T019',
    reference: 'buildings',
  });
}
