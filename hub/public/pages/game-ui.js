import { main, empty } from '../dom.js';
import { heading } from '../components/page.js';

export default function render() {
  heading('UI');
  main.append(empty('No interface designs yet.'));
}
