export function spellPower({ power, scaling = 0 }, mastery) {
  return power + scaling * (mastery - 1);
}
