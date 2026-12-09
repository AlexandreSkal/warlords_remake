import { effectFields, fields, heroDetail } from './heroes.js';

export default function render({ item }) {
  return heroDetail('items', item, 'Item', record => fields(record, { ...effectFields, multiplayer: 'Multiplayer' }));
}
