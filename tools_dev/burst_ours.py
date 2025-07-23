import sys,numpy as np
sys.path.insert(0,'src')
import render, skia
R=render.Renderer()
for n in range(1428,1490,4):
    f=R.frame(n).toarray(colorType=skia.kRGBA_8888_ColorType)[::2,::2,:3].astype(int)
    sat=(f.max(2)-f.min(2))>90
    py,px=np.nonzero(sat)
    rows=sat.sum(1); ys=np.nonzero(rows>2)[0]
    print(n, int(sat.sum()), (ys.min(),ys.max()) if len(ys) else None, np.percentile(py,[2,50,98]).round() if len(py) else None)
