"""check_film.py file part parts: reads a third of the film: pictures, repeated pictures, jumps in brightness or content"""
import cv2,sys,numpy as np
V,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); c=cv2.VideoCapture(V); N=int(c.get(7)); a,b=N*k//n,N*(k+1)//n; c.set(1,max(a-1,0)); p=None; d={}; m={}; i=max(a-1,0)
while i<b:
    ok,im=c.read()
    if not ok: print('unreadable at',i); break
    g=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(135,240),interpolation=cv2.INTER_AREA).astype('f4'); d[i]=0 if p is None else float(np.abs(g-p).mean()); m[i]=float(g.mean()); p=g; i+=1
q=sorted(d); print(f'part {k}: {a}..{i-1} of {N}, size {im.shape[1]}x{im.shape[0]}' if ok else '', 'same as before:',[x+1 for x in q[1:] if d[x]<.05][:12],'jumps:',[(x+1,round(d[x])) for x in q[2:-1] if d[x]>3*max(d[x-1],d[x+1],2)],'brightness %.0f..%.0f'%(min(m.values()),max(m.values())))
