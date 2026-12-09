import { api } from '../api.js';
import { main } from '../dom.js';
import { catalogList, fields, missingContent, pageTitle, panel } from './heroes.js';

export default async function render() {
  const { rules, schools } = await api('/api/hero-magic/schools');
  pageTitle('Magic');
  main.append(...(rules ? fields(rules, { mana: 'Mana', cooldown: 'Cooldown',
    masteryLevels: 'Mastery levels', counterMagic: 'Counter-magic' })
    : [panel('Magic rules', missingContent('systems/magic.json', 'spells'))]));
  main.append(catalogList('Schools', 'schools', schools, '/magic/', 'magic/<school>/school.json', 'spells'));
}
