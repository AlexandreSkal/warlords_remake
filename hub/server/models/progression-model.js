// Hub analysis curve. Base is the cost of reaching level 2; growth increases each later step.
export function xpForLevel({ base, growth }, level) {
  if (level < 1) throw new RangeError('Level must be at least 1');
  const index = level - 1;
  return index === 0 ? 0 : index * base + growth * index * (index - 1) / 2;
}

export function xpThresholds({ levelCap, xpCurve: { base, growth } }) {
  return Array.from({ length: levelCap }, (_, index) => xpForLevel({ base, growth }, index + 1));
}
