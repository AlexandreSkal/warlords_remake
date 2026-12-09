export const unitUrl = unit => '/races/' + unit.race + '/units/' + unit.id;
export const modelUrl = unit => unitUrl(unit) + '#model';
export const raceUrl = race => '/races/' + race.id;
