import { el } from '../dom.js';
import { itemOrigins, itemPicture, itemSlots } from '../hero-items.js';
import { effectFields, fields, heroDetail, panel } from './heroes.js';

export default function render({ item }) {
  return heroDetail('items', item, 'Item', record => [
    ...(record.slot ? [panel('Picture', el('img', { class: 'item-picture', src: itemPicture(record.id), alt: record.name }))] : []),
    ...fields({ ...record, slot: itemSlots.find(({ id }) => id === record.slot)?.name ?? record.slot,
      origin: itemOrigins[record.origin] ?? record.origin },
    { slot: 'Slot', kind: 'Kind', set: 'Set', origin: 'Origin', ...effectFields, multiplayer: 'Multiplayer' })]);
}
