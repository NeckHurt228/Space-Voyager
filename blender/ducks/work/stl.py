"""stl.py name out.jpg cols width [x0 y0 x1 y1 in parts of the picture] : all stills of one test on one sheet"""
import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,glob,re,cv2,numpy as np
n,o,co,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); cr=list(map(float,sys.argv[5:9])) or [0,0,1,1]; K=WORK + '/blenderkit/Blender Kit/shots/full/'; R=[]
for p in sorted(glob.glob(glob.escape(K)+n+'-still-*.png')):
    im=cv2.imread(p); H,W=im.shape[:2]; im=im[int(cr[1]*H):int(cr[3]*H),int(cr[0]*W):int(cr[2]*W)]; im=cv2.resize(im,(w,int(w*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(im,re.findall(r'(\d+)\.png',p)[0],(5,20),0,.6,(0,255,255),2); R.append(im)
while len(R)%co: R.append(np.zeros_like(R[0]))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+co]) for i in range(0,len(R),co)]),[1,90]); print(o,len(R))
