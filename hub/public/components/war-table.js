// The rules of the war map (T644), without any screen, as in WBC2 (0x578ee0, 0x598da0): each race with a capital holds lands, the
// rest belongs to nobody, and every province on the border of its lands can be attacked. After an attack the other races
// move too. There is no battle yet: what is attacked is taken.
const neighbours = item => [...item.land, ...item.sea];

// `load()` gives what `save(data)` kept: { race: [ids of provinces] }. Without `random` the other races stay where they are.
export function warTable(provinces, { load, save, random = null }) {
  const byId = new Map(provinces.map(item => [item.id, item]));
  const realms = provinces.filter(item => item.capital).map(capital => ({ race: capital.owner, capital, lands: new Set([capital]) }));
  const past = [];
  const picture = () => Object.fromEntries(realms.map(realm => [realm.race, [...realm.lands].map(item => item.id)]));
  const restore = data => { for (const realm of realms) realm.lands = new Set(data[realm.race].map(id => byId.get(id))); };
  function usable(data) {
    if (!realms.every(realm => Array.isArray(data?.[realm.race]))) return false;
    const all = realms.flatMap(realm => data[realm.race]);
    return all.every(id => byId.has(id)) && new Set(all).size === all.length;
  }
  const saved = load();
  if (usable(saved)) restore(saved);

  const holder = item => realms.find(realm => realm.lands.has(item)) ?? null;
  const targets = realm => new Set([...realm.lands].flatMap(neighbours).map(id => byId.get(id)).filter(item => !realm.lands.has(item)));
  const any = list => list[Math.floor(random() * list.length)];

  function take(realm, item) {
    const from = holder(item);
    from?.lands.delete(item);
    realm.lands.add(item);
    return { race: realm.race, item, from: from?.race ?? null };
  }

  // The chances are those of WBC2, where the largest realm moves far more often. What nobody holds is taken first. That the
  // others spare capitals and who has just attacked keeps every race in the game until there are battles.
  function others(attacker) {
    const alive = realms.filter(realm => realm !== attacker && realm.lands.size);
    const most = Math.max(...alive.map(realm => realm.lands.size));
    const largest = alive.length && any(alive.filter(realm => realm.lands.size === most));
    return alive.flatMap(realm => {
      if (random() * 100 > 150 / alive.length + 5 + (realm === largest ? 65 : 0)) return [];
      const possible = [...targets(realm)].filter(item => !item.capital && !attacker.lands.has(item));
      if (!possible.length) return [];
      let item = any(possible);
      for (let again = 0; again < 2 && holder(item); again++) item = any(possible);
      return [take(realm, item)];
    });
  }

  return { realms, holder, targets,
    // What changed hands, the attack first, or null when the province is not on the border.
    attack(realm, item) {
      if (!targets(realm).has(item)) return null;
      past.push(picture());
      const events = [take(realm, item), ...(random ? others(realm) : [])];
      save(picture());
      return events;
    },
    canUndo: () => past.length > 0,
    undo() {
      if (!past.length) return false;
      restore(past.pop());
      save(picture());
      return true;
    },
    home() {
      past.push(picture());
      for (const realm of realms) realm.lands = new Set([realm.capital]);
      save(picture());
    } };
}
