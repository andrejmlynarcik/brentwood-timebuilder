"""Builder registry shared by bhs_left.py / bhs_right.py."""
from bh_core import *

FUN = {}
TWO = ((4.45, 5.95),)
TWO5 = ((4.6, 6.15),)
THREE = ((4.45, 5.95), (7.15, 8.55))
THREE6 = ((4.5, 6.0), (7.15, 8.65))


def H(pid, **kw):
    """Register a single standard unit covering the whole street edge of the plot."""
    FUN[pid] = lambda b: std(b, **kw)


def add(pid, specs, edge=None, after=None):
    """Register a row of standard units on one plot. after(b, faces, xs) adds extras."""
    def fn(b):
        fs, xs = units(b, specs, edge)
        if after:
            after(b, fs, xs)
        return fs
    FUN[pid] = fn


def custom(pid):
    def deco(fn):
        FUN[pid] = fn
        return fn
    return deco


def words1(text, col="White", th=.34, cx=.5, mat=None):
    return [(text, col, th, cx, mat) if mat else (text, col, th, cx)]


def dorm_std(cxs, w=1.3, dz=.2, dh=.95, dmat="PaleRender", ww=.9):
    return tuple((cx, w, dz, dh, dmat, ww) for cx in cxs)
