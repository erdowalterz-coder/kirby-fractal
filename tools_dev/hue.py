exec(open('tools_dev/sample.py').read().split("a=fr(45)")[0])
import sys; sys.path.insert(0,'src')
from hilbert import hilbert
C=hilbert(4)*280+[39.5,166.2]
for n in (1428, 560):
  f=fr(n)
  out=[]
  for k in range(0,256,8):
    x,y=C[k]; x,y=int(round(x)),int(round(y))
    w=f[y-3:y+4,x-3:x+4].reshape(-1,3)
    w=w[w.max(1)>80]
    if len(w)==0: out.append((k,None)); continue
    m=w.mean(0)/255
    h,s,v=colorsys.rgb_to_hsv(*m); out.append((k, round(h*360), round(s,2), round(v,2)))
  print(n, out)
