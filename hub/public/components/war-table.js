// The rules of the war map (T644, owner 2026-12-29), without any screen. Each race with a capital has lands and one troop.
// The troop goes anywhere inside its lands in one move, and attacks every province on their border, wherever it stands:
// what it attacks is taken and the troop stands there. There is no battle yet.
export const neighbours = item => [...item.land, ...item.sea];

// `load()` gives what `save(data)` kept: { race: { at, lands } } with ids of provinces.
export function warTable(provinces, { load, save }) {
  const byId = new Map(provinces.map(item => [item.id, item]));
  const troops = provinces.filter(item => item.capital).map(capital => ({ race: capital.owner, capital, at: capital, lands: new Set([capital]) }));
  const past = [];
  const picture = () => Object.fromEntries(troops.map(troop => [troop.race, { at: troop.at?.id ?? null, lands: [...troop.lands].map(item => item.id) }]));
  const restore = data => {
    for (const troop of troops) {
      const { at, lands } = data[troop.race];
      troop.at = byId.get(at) ?? null;
      troop.lands = new Set(lands.map(id => byId.get(id)));
    }
  };
  function usable(data) {
    const all = [];
    for (const troop of troops) {
      const { at, lands } = data?.[troop.race] ?? {};
      if (!Array.isArray(lands) || (lands.length ? !lands.includes(at) : at !== null)) return false;
      all.push(...lands);
    }
    return all.every(id => byId.has(id)) && new Set(all).size === all.length;
  }
  const saved = load();
  if (usable(saved)) restore(saved);

  const holder = item => troops.find(troop => troop.lands.has(item)) ?? null;
  const targets = troop => new Set([...troop.lands].flatMap(neighbours).map(id => byId.get(id)).filter(item => !troop.lands.has(item)));
  const reach = troop => [...[...troop.lands].filter(item => item !== troop.at), ...targets(troop)];
  const remember = () => past.push(picture());

  return { troops, holder, targets, reach,
    // How many provinces away from the lands each province is.
    steps(troop) {
      const far = new Map([...troop.lands].map(item => [item, 0]));
      for (const item of far.keys())                                      // grows while it is read
        for (const id of neighbours(item)) if (!far.has(byId.get(id))) far.set(byId.get(id), far.get(item) + 1);
      return far;
    },
    move(troop, item) {
      if (!reach(troop).includes(item)) return false;
      remember();
      const loser = holder(item);
      if (loser && loser !== troop) {
        loser.lands.delete(item);
        if (loser.at === item) loser.at = loser.lands.has(loser.capital) ? loser.capital : [...loser.lands][0] ?? null;
      }
      troop.lands.add(item);
      troop.at = item;
      save(picture());
      return true;
    },
    canUndo: () => past.length > 0,
    undo() {
      if (!past.length) return false;
      restore(past.pop());
      save(picture());
      return true;
    },
    home() {
      remember();
      for (const troop of troops) {
        troop.lands = new Set([troop.capital]);
        troop.at = troop.capital;
      }
      save(picture());
    } };
}
