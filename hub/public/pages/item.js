import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Item',
    subject: 'item data',
    path: 'content/heroes/items/<item>/item.json',
    task: 'T020',
    reference: 'items',
  });
}
