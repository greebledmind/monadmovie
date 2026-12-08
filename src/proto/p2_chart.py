"""Motion study 2: vessel to coordinate (A1, A3). Section curves and parcels are the model's turns; the chart is (u - 1/2, v = w sqrt u);
the kept angle is advanced by its own rule, d(theta)/dt = 2 sqrt(1/2 - a cos theta), integrated separately and compared with the water."""
from lib import *
from scipy import integrate
import nous_panels as NP

NUM, TITLE, T_END = 2, 'a turn of water becomes one angle', 68.0
STAND = 'A1, A3: exact in the model'
LIMIT = 'A prescribed steady solution, not a driven flow: A1, A3. One angle for each surface; surfaces turn at different rates.'
SURFS, AM = (0.2, 0.35, 0.45), 0.35
VX, VY, VR = 170.0, 172.0, 92.0                                    # where the film's vessel and chart stand (logos_c)
CHX, CHY, SC = 470.0, 172.0, 148.0
RATE = aq.period(AM) / 6.5                                        # model time per second: the middle surface turns in 6.5 s
U, Wv, Vv, PM = NP.TURNS[AM]; TG = np.linspace(0, PM, 241); TH = np.unwrap(np.arctan2(Vv, 0.5 - U))
assert np.max(np.abs(np.gradient(TH, TG)[2:-2] - 2 * np.sqrt(U[2:-2]))) < 1e-3     # the angle has a rule of its own
theta_p = lambda t: float(np.interp((RATE * t) % PM, TG, TH))     # the followed parcel's chart angle, from the turn itself
T_K0 = 37.0
_sol = integrate.solve_ivp(lambda tau, th: 2 * np.sqrt(0.5 - AM * np.cos(th)), [RATE * T_K0, RATE * T_END], [theta_p(T_K0)], dense_output=True, rtol=1e-10, atol=1e-12)
theta_k = lambda t: float(_sol.sol(RATE * max(T_K0, t))[0])       # the kept angle, advanced alone
DIFF = max(abs(math.remainder(theta_k(_t) - theta_p(_t), 2 * math.pi)) for _t in np.linspace(37.0, 66.0, 59))
assert DIFF < 2e-3                                              # the angle alone and the water agree (the table of the turn is interpolated)

CAPS = [(1.5, 9.6, 'Water turning in a closed vessel. Seen in section, each parcel runs a closed curve.'),
        (10.2, 15.8, 'There is a description in which this motion is as plain as a hand on a dial.'),
        (16.6, 22.2, 'Change the coordinates. Every point travels to a new place, and every curve becomes a circle about one centre.'),
        (22.8, 29.6, 'The change is undone exactly, and made again. Nothing is forgotten: the motion is only renamed.'),
        (30.4, 36.0, 'On its circle a parcel is one angle: the hand of a dial.'),
        (37.0, 47.4, 'Advanced by a rule of its own while the water is hidden, the angle still agrees with it, on both sides of the vessel.'),
        (48.2, 57.6, 'Read instead only whether a parcel is above or below the midplane. Two that read alike soon read differently: no rule.'),
        (58.4, 66.2, 'A whole turn of water, read as one angle on each surface: a kept state that runs by itself.')]
STAGES = [(0, 'Encounter'), (10.2, 'Inquiry'), (16.6, 'A change of coordinates, and back'), (30.4, 'One angle'), (36.5, 'Realization: contraction'), (39.5, 'Verification'),
          (48.2, 'A second reading: failure'), (58.4, 'Formalization')]


def place(u, w, lam, side=1):                                     # a point of the section (lam = 0) carried to the chart (lam = 1)
    xs, ys = VX + side * VR * np.sqrt(u), VY - VR * w
    return xs + lam * (CHX + SC * (u - 0.5) - xs), ys + lam * (CHY - SC * w * np.sqrt(u) - ys)


def at(a, frac):                                                  # (u, w) on surface a at a fraction of its period
    u, w, v, P = NP.TURNS[a]; x = (frac % 1.0) * 240
    return float(np.interp(x, np.arange(241), u)), float(np.interp(x, np.arange(241), w))


def content(c, t, fade, emb, vin=1.0):
    vf = fade * vin                                                 # the vessel's own strength (it may arrive after the chart)
    lam = ss(17.0, 21.0, t) * (1 - ss(22.8, 25.6, t)) + ss(26.4, 29.4, t)
    fail = ss(48.2, 49.4, t) * (1 - ss(57.8, 58.8, t)); veil = win(t, 39.5, 43.6, 0.4)
    ca = ss(16.6, 17.4, t) * fade * (1 - fail)
    # the vessel in section: wall, still ring, turns, parcels
    NP.vessel(c, vf, VX, VY, VR, VR * NP.ETA, ring=False)
    for side in (1, -1): x, y = place(0.5, 0.0, 0.0, side); circ(c, x, y, 2.4, GOLD, 0.9 * vf, 1.0)      # the still ring, cut twice by the section
    for a in SURFS:
        u, w, v, P = NP.TURNS[a]
        for side in (1, -1): x, y = place(u, w, 0.0, side); line(c, list(zip(x, y)), CYAN, 0.26 * vf, 0.9)
        if ca > 0: x, y = place(u, w, lam, 1); line(c, list(zip(x, y)), CYAN, 0.75 * ca, 1.1)               # the right half, carried to the chart
        for j in range(3):
            uu, ww = at(a, RATE * t / P + j / 3.0); main = a == AM and j == 0
            for side in (1, -1):
                x, y = place(uu, ww, 0.0, side)
                if main: token(c, x, y, CYAN, vf * (1 - 0.6 * fail), 3.8)
                else: circ(c, x, y, 1.7, CYAN, 0.75 * vf * (1 - 0.7 * fail), fill=True)
            if ca > 0:
                x, y = place(uu, ww, lam, 1)
                if main:
                    xv, yv = place(uu, ww, 0.0, 1); thread(c, xv, yv, x, y, 0.35 * ca * vin * ss(0.02, 0.3, lam), 1.0, SILVER, 0.8); token(c, x, y, CYAN, ca, 3.8)
                else: circ(c, x, y, 1.7, CYAN, 0.75 * ca, fill=True)
    text(c, 'the vessel, in section', VX, VY + VR + 22, 9.5, SILVER, 0.7 * vf, 'c', TFI)
    la = ca * ss(0.9, 1.0, lam)
    circ(c, CHX, CHY, 2.4, GOLD, 0.9 * la, 1.0); text(c, 'the chart: every turn a circle', CHX, CHY + 0.45 * SC + 24, 9.5, SILVER, 0.75 * la, 'c', TFI)
    # the kept state: one angle, advanced alone
    ka = ss(36.5, 37.8, t) * fade * (1 - fail)
    if ka > 0:
        kx, ky, kr = 590.0, 108.0, 22.0; th = theta_k(t)
        circ(c, kx, ky, kr, GOLD, 0.8 * ka, 1.2); seg(c, kx, ky, kx - kr * math.cos(th), ky - kr * math.sin(th), GOLD, ka, 2.0)
        text(c, 'the angle alone', kx, ky - kr - 8, 9.5, SILVER, 0.8 * ka, 'c', TFI)
        cmp_ = ss(43.8, 45.0, t) * ka                             # laid against the water: the chart, and both sides of the vessel
        if cmp_ > 0:
            seg(c, CHX, CHY, CHX - SC * 0.5 * math.cos(th), CHY - SC * 0.5 * math.sin(th), GOLD, 0.8 * cmp_, 1.3)
            uu, ww = at(AM, RATE * t / PM)
            for side in (1, -1): x, y = place(uu, ww, 0.0, side); circ(c, x, y, 9, GOLD, 0.9 * cmp_, 1.3)
    if veil > 0:
        rect(c, VX - VR - 10, VY - VR - 10, VX + VR + 10, VY + VR + 10, INK, 0.6 * veil, fill=True); rect(c, CHX - 82, CHY - 82, CHX + 82, CHY + 82, INK, 0.6 * veil, fill=True)
        text(c, 'the water runs on, unseen', (VX + CHX) / 2 - 26, VY + VR + 4, 10.5, SILVER, 0.85 * veil, 'c', TFI)
    # a reading with no rule: above or below the midplane
    if fail > 0:
        seg(c, VX - VR - 14, VY, VX + VR + 14, VY, SILVER, 0.5 * fail * fade, 0.9, (4, 4))
        text(c, 'upper', VX - VR - 18, VY - 6, 9, SILVER, 0.75 * fail * fade, 'r'); text(c, 'lower', VX - VR - 18, VY + 13, 9, SILVER, 0.75 * fail * fade, 'r')
        adv = 0.2 * ss(51.0, 54.5, t); brk = ss(54.5, 55.3, t); pts = []
        for f0, col in ((0.08, CYAN), (0.40, WH)):
            uu, ww = at(AM, f0 + adv); x, y = place(uu, ww, 0.0, 1); pts.append((x, y)); token(c, x, y, col, fail * fade, 4.2); circ(c, x, y, 8, col, 0.7 * fail * fade, 1.0)
        fr = np.linspace(0.08 + adv, 0.40 + adv, 60); cu = [place(*at(AM, f), 0.0, 1) for f in fr]          # the class they shared, carried by the flow
        up = [(x, y - 5 * brk) for x, y in cu if y < VY]; dn = [(x, y + 5 * brk) for x, y in cu if y >= VY]
        line(c, up, GOLD, 0.9 * fail * fade, 2.0); line(c, dn, GOLD, 0.9 * fail * fade, 2.0)
        if brk > 0 and up and dn:
            bx, by = up[-1][0], VY
            for s in (-1, 1): seg(c, bx - 5, by + s * 2, bx + 5, by + s * 7 * brk, WH, 0.9 * brk * fail * fade, 1.3)
            circ(c, bx, by, 16 * win(t, 54.5, 55.5, 0.4), WH, 0.5 * win(t, 54.5, 55.5, 0.4) * fade, 1.0)
        ax, ay = 452.0, 126.0; ar = ss(55.4, 56.6, t) * fail * fade
        text(c, 'what this reading keeps', ax, ay - 30, 9.5, SILVER, 0.75 * fail * fade, 'c', TFI)
        circ(c, ax, ay, 4.6, GOLD, fail * fade, fill=True); text(c, 'upper', ax - 14, ay + 3.5, 9.5, SILVER, 0.8 * fail * fade, 'r')
        circ(c, ax, ay + 56, 3.2, GOLD, 0.9 * fail * fade, 1.2); text(c, 'lower', ax - 14, ay + 59.5, 9.5, SILVER, 0.8 * fail * fade, 'r')
        if ar > 0:
            arrow(c, ax, ay + 9, ax, ay + 9 + 38 * ar, SILVER, 0.9 * ar, 1.2, 5)
            p = skia.Path(); p.moveTo(ax + 7, ay - 4); p.cubicTo(ax + 40, ay - 26, ax + 40, ay + 22, ax + 9, ay + 5); c.drawPath(p, paint(SILVER, 0.9 * ar, 1.2)); arrow(c, ax + 15, ay + 8.6, ax + 9, ay + 5, SILVER, 0.9 * ar, 1.2, 5)
            text(c, 'two ways out of one state', ax, ay + 86, 9.5, WH, 0.85 * ar, 'c', TFI)


if __name__ == '__main__': run(sys.modules[__name__])
