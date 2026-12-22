# poselib.py - words for pose files:  from poselib import *
from props import prop, COLORS as PROP_COLORS          # noqa: F401  (@prop registers your own props)
from shapes import V, rot, euler, norm, spline, D      # noqa: F401

POSES = {}


def pose(name, **k):
    """one drawing with a character. See references/characters-and-props.md for every key"""
    POSES[name] = k


def scene(name, things, **k):
    """drawing without a character (places, clouds, props). things = [('prop', dict(...)), ...]"""
    POSES[name] = dict(figures=[], scene=things, **k)


def icon(name, things, az=-22, el=14, dist=9.5, fit=.86, **k):
    """square symbol 'ic_<name>'. All icons share one camera and fill the same part of their picture, so they look like a set"""
    scene('ic_' + name, things, camera=cam(az, el, dist, 62), fit=fit, **k)


def cam(az=0, el=5, dist=12, lens=50, target=(0, 0, 0), roll=0, aspect=(1, 1)):
    """az > 0 looks from the picture's right side. Small lens (20-26) + small dist = strong perspective, fists get huge."""
    return dict(az=az, el=el, dist=dist, lens=lens, target=target, roll=roll, aspect=aspect)


def arm(shoulder=(0, 0, 0), elbow=(12, 0, 0), hand='grip', big=1.0, long=1.0, wrist=(0, 0, 0)):
    """shoulder = (lift, spread, swing): lift 0 hangs, 90 straight ahead, 170 up. spread tilts sideways: for a RAISED arm + is outwards on
    the right and - on the left, for a hanging arm the other way round. swing turns a lifted arm to the side. hand: grip, fist, open"""
    return dict(shoulder=shoulder, elbow=elbow, wrist=wrist, hand_type=hand, big=big, long=long)


def leg(hip=(0, 0, 0), knee=(0, 0, 0), foot=(0, 0, 0)):
    """hip x lifts forward, knee x bends back with negative values"""
    return dict(hip=hip, knee=knee, foot=foot)


# ready body shapes
HERO = {'UpperTorso': (1.45, 1.12, 1.35), 'LowerTorso': (1.15, 1, 1.15), 'Arm': (1.45, 1.12, 1.45), 'Hand': 1.45, 'Head': 1.45, 'Leg': (1.1, .9, 1.1)}
NORMAL = {'Head': 1.45, 'Hand': 1.15}
