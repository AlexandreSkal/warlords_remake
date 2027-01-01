// Dust of a heavy piece that sweeps over the ground (T727). Worked out from the way of the piece, not simulated, so any moment can be shown.
const low = 0.16;     // Metres over its lowest point where the piece still scrapes.
const near = 0.45;    // Highest place of its middle that can touch the ground at all.
const fast = 5;       // Metres in a second; a slower piece raises nothing.
const drag = 3.2;     // How soon the air stops dust.
const fall = 9.8;

function dice(seed) { // The same numbers every time.
  let state = seed;
  return (from, to) => {
    state = (state + 0x6d2b79f5) | 0;
    let value = Math.imul(state ^ (state >>> 15), 1 | state);
    value = (value + Math.imul(value ^ (value >>> 7), 61 | value)) ^ value;
    return from + ((value ^ (value >>> 14)) >>> 0) / 4294967296 * (to - from);
  };
}

// path: [{ t, x, y, z }], the middle of the piece in metres, y up, by time. marks: the stretches where it scrapes.
export function sweep(path, size = 1) {
  const steps = path.slice(1).map((point, index) => {
    const before = path[index];
    const seconds = point.t - before.t;
    const way = { x: (point.x - before.x) / seconds, z: (point.z - before.z) / seconds };
    return { ...point, seconds, way, speed: Math.hypot(way.x, way.z) };
  });
  const floor = Math.min(...path.map(point => point.y));
  const marks = [];
  let open = null;
  for (const step of steps) {
    if (step.y < Math.min(floor + low, near) && step.speed > fast) {
      if (!open) marks.push(open = []);
      open.push(step);
    } else open = null;
  }

  const random = dice(7);
  const puffs = [];
  const add = (step, speed, more) => puffs.push({ at: step.t, x: step.x, y: 0.05, z: step.z, vx: speed[0], vy: speed[1], vz: speed[2], turn: random(0, 6.28), ...more });
  for (const mark of marks) {
    let owed = 0;
    for (const step of mark) {
      const ahead = [step.way.x / step.speed, step.way.z / step.speed];
      owed += step.speed * step.seconds * 44; // Puffs for each metre of ground.
      for (; owed >= 1; owed -= 1) {
        const aside = random(-1, 1);
        const push = random(0.15, 0.5) * Math.min(step.speed, 14) * size;
        if (random(0, 1) < 0.55) {
          add(step, [ahead[0] * push - ahead[1] * aside * 1.2, random(0.2, 1.3) * size, ahead[1] * push + ahead[0] * aside * 1.2],
            { life: random(0.55, 1.05), from: 0.16 * size, to: random(0.35, 0.75) * size, strong: random(0.3, 0.5) });
        } else {
          add(step, [ahead[0] * push * 0.9 - ahead[1] * aside * 1.5, random(1.6, 4.4) * size, ahead[1] * push * 0.9 + ahead[0] * aside * 1.5],
            { earth: true, life: 1, from: random(0.035, 0.11) * size, strong: 0.5 });
        }
      }
    }
    const hit = mark.reduce((best, step) => (step.y < best.y ? step : best));
    for (let index = 0; index < 26; index += 1) {
      const turn = (index + random(0, 0.8)) / 26 * Math.PI * 2;
      const push = random(1.4, 3.6) * size;
      add(hit, [Math.cos(turn) * push + hit.way.x * 0.1, random(0.3, 1.6) * size, Math.sin(turn) * push + hit.way.z * 0.1],
        { burst: true, life: random(0.7, 1.15), from: 0.2 * size, to: random(0.5, 0.85) * size, strong: random(0.32, 0.5) });
    }
  }
  return { puffs, marks: marks.map(mark => mark.map(({ t, x, z }) => ({ t, x, z }))) };
}

// Where a puff is at `time`, how large and how thick; null when it is not there.
export function puffAt(puff, time) {
  const age = time - puff.at;
  if (age < 0 || age > puff.life) return null;
  const share = age / puff.life;
  if (puff.earth) {
    const y = puff.y + puff.vy * age - fall / 2 * age * age;
    return y < 0 ? null : { x: puff.x + puff.vx * age, y, z: puff.z + puff.vz * age, size: puff.from, alpha: puff.strong * 2 * (1 - share) ** 0.3 / 2 };
  }
  const gone = (1 - Math.exp(-drag * age)) / drag;
  return { x: puff.x + puff.vx * gone, y: puff.y + puff.vy * gone, z: puff.z + puff.vz * gone,
    size: puff.from + (puff.to - puff.from) * Math.sqrt(share), alpha: puff.strong * Math.min(age / 0.04, 1) * (1 - share) ** 2 };
}
