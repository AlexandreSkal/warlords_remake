export const unitUrl = unit => '/races/' + unit.race + '/units/' + unit.id;
export const modelUrl = unit => unitUrl(unit) + '#model';
export const raceUrl = race => '/races/' + race.id;
export const buildingUrl = building => raceUrl({ id: building.race }) + '/buildings/' + building.id;
export const referenceUrl = (dataset, key) => '/reference/' + dataset + (key === undefined ? '' : '/' + key);
