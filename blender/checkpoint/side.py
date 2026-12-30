"""side.py OUT.png img img ... : test pictures side by side, with the edge smoothing of the finished video"""
import cv2,numpy as np,sys,finish3 as F
L=[F.smooth(cv2.imread(n)[...,::-1])[...,::-1] for n in sys.argv[2:]]; h=min(i.shape[0] for i in L); cv2.imwrite(sys.argv[1],np.hstack([cv2.resize(i,(i.shape[1]*h//i.shape[0],h)) for i in L]))
