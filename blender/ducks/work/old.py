"""old.py scene step cols width x y w h : pictures of the finished scene (old version), cropped"""
import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,cv2,numpy as np
S=WORK; s,a,b,st,co,w=sys.argv[1],*map(int,sys.argv[2:7]); x,y,cw,ch=map(int,sys.argv[7:11]); v=cv2.VideoCapture(f"{S}/blenderkit/Blender Kit/shots/final/{s}.mp4"); i=0; T=[]
while True:
    ok,im=v.read(); i+=1
    if not ok or i>b: break
    if i>=a and (i-a)%st==0: q=cv2.resize(im[y:y+ch,x:x+cw],(w,w*ch//cw),interpolation=cv2.INTER_AREA); cv2.putText(q,str(i),(6,26),0,.8,(0,255,255),2); T.append(q)
while len(T)%co: T.append(T[0]*0)
cv2.imwrite(f"{S}/chk/old_{s}_{a}.jpg",np.vstack([np.hstack(T[k:k+co]) for k in range(0,len(T),co)]),[1,86])
