import { effectFields, fields, heroDetail } from './heroes.js';

export default function render({ ability }) {
  return heroDetail('abilities', ability, 'Ability', record => fields(record, effectFields));
}
