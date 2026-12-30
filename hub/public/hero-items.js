// The places of the hero sheet, in its order. `model`: seen on the hero in the match, so the item gets a 3D model.
export const itemSlots = [
  { id: 'weapon', name: 'Weapon', model: true },
  { id: 'shield', name: 'Shield', model: true },
  { id: 'standard', name: 'Standard', model: true },
  { id: 'helm', name: 'Helm', model: true },
  { id: 'armor', name: 'Armor', model: true },
  { id: 'gloves', name: 'Gloves' },
  { id: 'boots', name: 'Boots' },
  { id: 'belt', name: 'Belt' },
  { id: 'necklace', name: 'Necklace' },
  { id: 'ring', name: 'Ring' },
];

export const itemOrigins = {
  artifact: 'Artifact of WBC2',
  wbc2: 'Named in WBC2',
  new: 'New, WBC2 has none of this kind',
  basic: 'Worn on the back with a shield',
};

export const itemPicture = id => '/model-assets/heroes/items/' + id + '/picture.jpg';

export function itemsBySlot(items) {
  const known = new Set(itemSlots.map(({ id }) => id));
  return [...itemSlots.map(slot => ({ ...slot, items: items.filter(item => item.slot === slot.id) })),
    { id: null, name: 'Without a slot', items: items.filter(item => !known.has(item.slot)) }]
    .filter(group => group.items.length);
}
