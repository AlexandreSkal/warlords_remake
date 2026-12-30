"""Measures of the Unicorn for the kit of the Humans (art/models/humans/kit/mount.py, T703): the shared horse in his white coat, 2.0 m to the ears; horn, beard and collar
where units/make_unicorn_gear.py put them (places.json)."""
U = dict(wbc2='AEDX', stands=2, sheets={}, name='Unicorn', slug='unicorn', height=2.0, view=4.6)
MOUNT = dict(
    name='Unicorn', point=1,      # he strikes with the first piece, the horn
    J=dict(pelvis=(0, .60, 1.24), spine_01=(0, .20, 1.20), spine_02=(0, -.20, 1.22), neck_01=(0, -.52, 1.42), head=(0, -.86, 1.80), tail_01=(0, .86, 1.36), tail_02=(0, 1.02, .95), tail_03=(0, 1.10, .55),
           upperarm=(.17, -.42, 1.08), lowerarm=(.18, -.43, .56), hand=(.19, -.44, .20), thigh=(.17, .60, 1.14), calf=(.19, .58, .87), foot=(.19, .81, .57), ball=(.20, .72, .16)),      # those of the Barbarian Titan: the same horse
    toe=(9, .13), hair=.03,
    pieces=dict(horn=dict(at=(.392, 0, .352), turn=(.9304, 0, .3665, 0), bone='head'), beard=dict(at=(.44, 0, .182), turn=(.0698, 0, -.9976, 0), bone='head'), collar=dict(at=(.245, 0, .065), turn=(1, 0, 0, 0), bone='skin')),
)
