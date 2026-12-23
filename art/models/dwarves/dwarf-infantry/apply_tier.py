"""Show the Dwarf Infantry gear for the given upgrade levels.

blender dwarf-infantry.blend -P apply_tier.py -- --armor 2 --weapon 2

Reads gear-tiers.json next to this script. For every socket it shows the one
gear collection the levels select and hides the others. It only changes
visibility: gear is never moved, re-parented or keyed. Add --save to write
the file.
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))


def load_tiers(path=os.path.join(HERE, 'gear-tiers.json')):
    with open(path) as f:
        return json.load(f)


def all_gear_ids(tiers):
    ids = set(tiers.get('base', {}).values())
    for levels in tiers['tracks'].values():
        for slots in levels.values():
            ids.update(slots.values())
    return ids


def selection(tiers, levels):
    """Map each socket to the gear id selected by {track: level}."""
    chosen = dict(tiers.get('base', {}))
    for track, level in levels.items():
        table = tiers['tracks'][track]
        if str(level) not in table:
            raise ValueError(f'{track} has no level {level}; known {sorted(table)}')
        chosen.update(table[str(level)])
    return chosen


def apply(levels, tiers=None):
    tiers = tiers or load_tiers()
    chosen = selection(tiers, levels)
    visible = set(chosen.values())
    for gear_id in all_gear_ids(tiers):
        coll = bpy.data.collections.get(gear_id)
        if coll is None:
            continue  # verify.py reports missing gear
        hidden = gear_id not in visible
        coll.hide_render = hidden
        coll.hide_viewport = hidden
        for obj in coll.all_objects:
            obj.hide_render = hidden
            obj.hide_set(hidden)
    return chosen


def main(argv):
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--armor', type=int, default=1)
    parser.add_argument('--weapon', type=int, default=1)
    parser.add_argument('--save', action='store_true')
    args = parser.parse_args(argv)
    chosen = apply({'armor': args.armor, 'weapon': args.weapon})
    print('GEAR ' + json.dumps(chosen, sort_keys=True))
    if args.save:
        bpy.ops.wm.save_mainfile()


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
