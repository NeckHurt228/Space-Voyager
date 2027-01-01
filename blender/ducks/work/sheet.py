"""sheet.py out.jpg first last step cols width [x0 y0 x1 y1] : film pictures on one sheet"""
import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import cv2,sys,numpy as np
o,a,b,st,co,w=sys.argv[1],*map(int,sys.argv[2:7]); cr=list(map(int,sys.argv[7:11])) or [0,0,1080,1920]; V=sys.argv[11] if len(sys.argv)>11 else WORK + '/deliver/duck-raft-full-v3d.mp4'
c=cv2.VideoCapture(V); R=[]; c.set(1,a-1)
for f in range(a,b+1):
    ok,im=c.read()
    if (f-a)%st: continue
    t=im[cr[1]:cr[3],cr[0]:cr[2]]; t=cv2.resize(t,(w,int(w*t.shape[0]/t.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(t,str(f),(5,18),0,.55,(0,255,255),2); R.append(t)
while len(R)%co: R.append(np.zeros_like(R[0]))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+co]) for i in range(0,len(R),co)]),[1,90]); print(o,len(R))
