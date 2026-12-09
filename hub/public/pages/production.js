import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Production',
    subject: 'production data',
    path: 'tasks/',
    task: 'T025',
  });
}
