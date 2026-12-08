"""Part V of LOGOS in the animatic: the scenes of motion studies 7, 8 and 9, drawn by their own content functions (provisional)."""
import sys
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import lib, p1_contraction as P1, p2_chart as P2, p3_exchange as P3, p4_junction as P4, p5_ensemble as P5, p7_witness as P7, p8_search as P8, p9_shared as P9
from core import ss, win


def _scene(mod, kind):
    def f(c, k, u, tb, tq):
        if k == kind:                                                # the study's last caption is the scene's finding: it is set in gold
            mod.content(c, tb, 1.0, True); lib.captions(c, tb, mod.CAPS[:-1]); lib.captions(c, tb, mod.CAPS[-1:], col=lib.GOLD)
        else: mod.content(c, mod.T_END - 2.0, 1.0, True)             # the scene at rest, under a question or a finding
    return f


class Clip:
    """A passage of a motion study played inside a beat: study time runs through `segs`, end to end. Captions are in study time."""
    def __init__(self, mod, segs, caps, extra=None, fade=None):
        self.mod, self.segs, self.caps, self.extra, self.fade = mod, segs, caps, extra, fade
        self.dur = sum(b - a for a, b in segs)

    def when(self, tb):
        for a, b in self.segs:
            if tb <= b - a: return a + tb
            tb -= b - a
        return self.segs[-1][1]

    def __call__(self, c, tb, words=True):
        t = self.when(tb)
        self.mod.content(c, t, self.fade(tb) if self.fade else 1.0, True, **(self.extra(tb) if self.extra else {}))
        if words: lib.captions(c, t, self.caps, win(tb, 0.0, self.dur, 0.5))


C1 = Clip(P1, [(17.4, 51.4)], [(17.6, 20.2, 'On a dial of twelve, a reading keeps only which of three squares the state lies on.')] + P1.CAPS[3:9])
C2 = Clip(P2, [(21.6, 46.6)], [(21.9, 29.8, 'One turn of a closed circulation. The chart is the vessel in other coordinates: the change is undone exactly, and made again.')] + P2.CAPS[4:6],
          extra=lambda tb: dict(vin=ss(0.0, 1.4, tb)))
C3 = Clip(P3, [(0.5, 26.9), (46.0, 57.0)], [(1.5, 9.8, 'Two vessels tuned three to two, drawn as coupled pendulums. One is set swinging. After one period the other holds all the motion.'),
                                             P3.CAPS[1], P3.CAPS[2], P3.CAPS[5]])
C4 = Clip(P4, [(0.4, 9.0), (15.4, 52.4)], [P4.CAPS[0], (15.6, 23.6, 'One high, one low: the level settles at one third, the mean of the three. Trade the inputs and the level does not move.'), P4.CAPS[3],
                                            (32.6, 43.8, 'A strict detector with its bias between one third and two thirds reads the level as NAND. From NAND, every function.'), P4.CAPS[5]])
C5 = Clip(P5, [(33.0, 64.0), (67.4, 83.0)], [(35.0, 44.6, 'The read. Each return lands somewhere in a wide scatter.'), P5.CAPS[5], P5.CAPS[6], (67.6, 71.5, 'Now the opposite offset.'), P5.CAPS[8],
                                               (77.2, 82.8, 'At a quarter turn the centre returns to zero. Averaged over returns that share one ψ, the centre moves as cos ψ, in proportion to K.')],
          fade=lambda tb: ss(0.4, 1.6, tb))
CLIPS = {(5, 'show2'): C1, (6, 'case'): C2, (8, 'show3'): C3, (9, 'show'): C4, (12, 'b7'): C5}

VIS = {14: _scene(P7, 'v7'), 15: _scene(P8, 'v8'), 16: _scene(P9, 'v9')}
NOTES = dict(v7='scene of motion study 7 · toy carrier', v8='scene of motion study 8 · toy searches', v9='scene of motion study 9 · toy runs',
             seedA='seed: addresses, distance, halving', seedB='seed: a table that is a sum of parts', seedC='seed: two steps as one', seedD='seed: the network as a tree', seedE='seed: inside and outside')
