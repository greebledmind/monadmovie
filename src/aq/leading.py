"""Leading-order read against the dynamics, on the paper's three surfaces (a = 0.15, 0.30, 0.42).
Computed here, not in the paper: the paper proves the limit and bounds the remainder; it gives no finite-alpha values.
Run: python3 leading.py [eta ...]"""
import sys
import numpy as np
import aq
b, rho = np.array([0.7, -1.1, 0.9]), np.array([1.2, 0.8, 1.5])
phi, mu = np.array([0.4, 1.9, 3.3]), 0.5
F = aq.seam_force(b, rho, phi)
als = (0.01, 0.005, 0.0025)
etas = [float(x) for x in sys.argv[1:]] or [aq.HOME]
for eta in etas:
    print('height / width = %.2f' % eta)
    for a in (0.15, 0.30, 0.42):
        pr = aq.pair_profiles(a, Hc=eta); sh = aq.shape(pr['s'], pr['j'], pr['g'])
        cp = aq.normal_form(sh['K'], pr['S'], mu, F, 1.0)
        for sc in (0.5, 1.0, 2.0, 4.0):
            om = tuple(sc * np.array([1.0, 1.3, 2.3]))
            vals = []
            for al in als:
                full, aff = aq.return_angles(a, al, mu, b, rho, phi, om=om, Hc=eta)
                vals.append((full - aff) / al ** 6)
            c0, c1, c2 = np.linalg.solve(np.array([[1, al, al * al] for al in als]), np.array(vals))
            print('  a=%.2f  K=%-10.6g S=%.4f  freq x%-3g  integrated/paper = %.4f   next order = %7.0f x alpha   (per unit frequency x turn: %.1f)' % (a, sh['K'], pr['S'], sc, c0 / cp, c1 / c0, c1 / c0 / (sc * pr['S'])))
