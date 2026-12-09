import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Feedback inbox',
    subject: 'inbox data',
    path: 'content/feedback/',
    task: 'T018',
  });
}
