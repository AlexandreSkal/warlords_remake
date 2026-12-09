import { effectFields, fields, heroDetail } from './heroes.js';

export default function render({ skill }) {
  return heroDetail('skills', skill, 'Skill', record => fields(record, effectFields));
}
