// Expected power for Hub analysis; the lockstep formula is undecided.
export function spellPower({ power, scaling = 0 }, mastery) {
  if (mastery < 1) throw new RangeError('Mastery must be at least 1');
  return power + scaling * (mastery - 1);
}
