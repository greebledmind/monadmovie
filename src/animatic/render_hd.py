"""The whole film at 1920x1080, 60 fps, audience framing (no production band).

Nothing in the animatic is changed: every movement is drawn by its own code on a canvas scaled by 3, at the exact time
of each frame. The plates are drawn live by plates/nous2.py at full size (the 640x360 build reads them through
core.base_canvas the same way when NOUS_LIVE=1). The sound has its own clock and is joined afterwards.

    python3 render_hd.py f0 f1 out.mp4        # frames at 60 fps, 0 .. tl.TOTAL x 60; ranges may run side by side
    python3 render_hd.py still T out.png      # one frame, at film time T seconds
"""
import os, sys, time, subprocess
os.environ['NOUS_AUDIENCE'] = '1'; os.environ['NOUS_LIVE'] = '1'
os.environ.pop('NOUS_ANNOTATE', None)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skia
import core
OW, OH, FPS = 1920, 1080, 60
core.FPS = FPS                                          # before the movements copy it: the plate's grain and the sweeps count output frames
import tl
import nous_panels as NP
import logos_c as LC

S = OW / core.W
NP.SURF = skia.Surface(OW, OH); LC.SURF = skia.Surface(OW, OH)

def _prep(surf):
    c = surf.getCanvas(); c.restoreToCount(1); c.resetMatrix(); c.scale(S, S)

def frame(T):
    if T < tl.T_LOGOS or T >= tl.T_B2:
        _prep(NP.SURF)
        if T < tl.T_B1: NP.frame_n1(T, T)
        elif T < tl.T_LOGOS: NP.frame_bridge(T - tl.T_B1, T, True)
        elif T < tl.T_N2: NP.frame_bridge(T - tl.T_B2, T, False)
        else: NP.frame_n2(T - tl.T_N2, T)
        return NP.grab()
    _prep(LC.SURF); LC.frame_logos(T - tl.T_LOGOS, T); return LC.grab()

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        from PIL import Image
        Image.fromarray(frame(float(sys.argv[2]))[:, :, :3]).save(sys.argv[3]); sys.exit(0)
    f0, f1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    f1 = min(f1, int(round(tl.TOTAL * FPS)))
    tmp = out + '.part.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (OW, OH), '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-g', '120', '-threads', '2', tmp], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1):
        enc.stdin.write(frame(f / FPS).tobytes())
    enc.stdin.close(); rc = enc.wait()
    if rc == 0: os.replace(tmp, out)
    print(out, f1 - f0, 'frames', '%.1f fps' % ((f1 - f0) / max(1e-6, time.time() - t0)), 'rc', rc)
