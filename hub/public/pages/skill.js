import { emptyPage } from '../components/empty-page.js';

export default function render() {
  emptyPage({
    title: 'Skill',
    subject: 'skill data',
    path: 'content/heroes/skills/<skill>.json',
    task: 'T020',
    reference: 'hero-skills',
  });
}
