"""Render a range of animatic frames: python3 build.py f0 f1 out.mp4"""
import sys, os, time
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import tl, core
import nous_panels as NP
import logos_c as LB

def frame(T):
    if T < tl.T_B1: NP.frame_n1(T, T); return NP.grab()
    if T < tl.T_LOGOS: NP.frame_bridge(T - tl.T_B1, T, True); return NP.grab()
    if T < tl.T_B2: LB.frame_logos(T - tl.T_LOGOS, T); return LB.grab()
    if T < tl.T_N2: NP.frame_bridge(T - tl.T_B2, T, False); return NP.grab()
    NP.frame_n2(T - tl.T_N2, T); return NP.grab()

if __name__ == '__main__':
    f0, f1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    tmp = out + '.part.mp4'
    enc = core.encoder(tmp)
    t0 = time.time()
    for f in range(f0, f1):
        enc.stdin.write(frame(f / core.FPS).tobytes())
    enc.stdin.close(); rc = enc.wait()
    if rc == 0: os.replace(tmp, out)
    print(out, f1 - f0, 'frames', '%.1f fps' % ((f1 - f0) / (time.time() - t0)), 'rc', rc)
