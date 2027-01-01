"""blender -b --factory-startup --python-exit-code 1 -P art/pipeline/tools/test_join_unit.py

Every piece of a texture gets the same density and no piece is drawn out: the long faces of a mace came out of the unwrapping squeezed to a thread,
the same density then made them many times as long as the picture, and the body shrank to a tenth of it (T727).
"""
import os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import join_unit as ju

# a face of .86 x .03 m squeezed to a thread in the picture, and a square of .5 m that is far too small there
at = [(0, 0, 0), (.86, 0, 0), (.86, .03, 0), (0, .03, 0), (2, 0, 0), (2.5, 0, 0), (2.5, .5, 0), (2, .5, 0)]
uv = [(0, 0), (.86, 0), (.86, .0001), (0, .0001), (0, .9), (.05, .9), (.05, .95), (0, .95)]
me = bpy.data.meshes.new('m'); me.from_pydata(at, [], [(0, 1, 2, 3), (4, 5, 6, 7)]); o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o)
for l, q in zip(me.uv_layers.new(name='UVMap').data, uv): l.uv = q
ju.even(o)
lay = me.uv_layers['UVMap'].data; d = ju.density(o); long = [max((lay[i].uv - lay[j].uv).length for i in p.loop_indices for j in p.loop_indices) for p in me.polygons]
assert np.allclose(d, d[0], rtol=1e-3), f'the same density everywhere: {d}'
assert np.allclose(np.array(long) / d[0], [.8605, .7071], rtol=1e-2), f'no piece is drawn out: {long}'
print('ok')
