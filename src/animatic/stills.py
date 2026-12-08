"""Contact sheet of animatic frames: python3 stills.py out.jpg cols T1 T2 ...  (T in seconds of the whole animatic)"""
import sys
import numpy as np, skia
import build, core
out, cols, Ts = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3:]]
fr = [build.frame(T).copy() for T in Ts]
h, w = fr[0].shape[:2]; rows = (len(fr) + cols - 1) // cols
sheet = np.zeros((rows * h, cols * w, 4), np.uint8); sheet[..., 3] = 255
for i, f in enumerate(fr): sheet[(i // cols) * h:(i // cols + 1) * h, (i % cols) * w:(i % cols + 1) * w] = f
skia.Image.fromarray(sheet, colorType=skia.kRGBA_8888_ColorType).save(out, skia.kJPEG, 90)
print(out, sheet.shape)
