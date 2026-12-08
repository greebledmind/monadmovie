"""How far the ensemble read holds: the coset mean of (true return - affine reference) at finite alpha,
against the paper's leading value (44). Computed here; the paper gives the limit, not these values.
Run: python3 window.py eta a [N]"""
import sys
import numpy as np
import aq
eta, a = float(sys.argv[1]), float(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 12
b, rho = np.array([0.7, 1.1, 0.9]), np.array([1.2, 0.8, 1.5])
pr = aq.pair_profiles(a, Hc=eta); sh = aq.shape(pr['s'], pr['j'], pr['g'])
lead = aq.read_mean(sh['K'], b, rho, 0.0)
grid = (np.arange(N) + 0.5) * 2 * np.pi / N
out = []
for al in (0.02, 0.01, 0.005):
    tot = 0.0
    for p1 in grid:
        for p2 in grid:
            full, aff = aq.return_angles(a, al, 0.0, b, rho, np.array(aq.triad(p1, p2, 0.0)), Hc=eta)
            tot += full - aff
    out.append(tot / N / N / al ** 6 / lead)
print('eta %.2f a %.2f K %.6g S %.4f  mean read / leading value at alpha 0.02, 0.01, 0.005:  %.4f  %.4f  %.4f' % (eta, a, sh['K'], pr['S'], out[0], out[1], out[2]))
