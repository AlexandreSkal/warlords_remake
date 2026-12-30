"""Clips of the Longbow (T703), read by art/models/humans/kit/make_clips.py: those of every elven archer, ../../units/archer.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../units'))
import archer
globals().update(archer.clips(leg=.865, shoulder=1.465, arm=1.09, brace=.187))
