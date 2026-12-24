// The map of every game mechanic (T251), content/mechanics-map/. No DOM here:
// pages/mechanics-map.js draws it and server/schema/mechanics-map.js checks it.

export const segments = ['economy', 'match', 'construction', 'production', 'combat', 'control',
  'terrain', 'vision', 'weather', 'heroes', 'magic', 'neutral'];
export const origins = ['wbc2', 'aoe2', 'own'];
export const decisions = ['same', 'changed', 'own', 'unused', 'later', 'open'];
export const certainties = ['confirmed', 'observed', 'manual', 'guess'];
export const unrealStates = ['none', 'partial', 'done'];
