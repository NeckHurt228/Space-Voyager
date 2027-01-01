import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,WORK); import chin, numpy as np, math
K=chin.K
def lip(f,z):
    """height of the lower lip (front) and of the lowest chin point over the sea, when the mouth height is .44+z"""
    M,o=chin.pose(f,-z); q=np.array([[1.985-.92,0,.08-.10+.10]])@chin.R('y',chin.jaw(f)).T+np.array([.92,0,-.10]); p=(q*K)@M.T+o; P,xs=chin.body(f,-z); h=P[...,2]-chin.seaz(P[...,0],P[...,1],f)
    return float(p[0,2]-chin.seaz(p[:,0],p[:,1],f)[0]), float(h[xs>=1.25].min()), float(h[-8:].min())
ride=lambda f: -.19+.6*float(chin.seaz(np.array([2.9]),np.array([-.6]),f)[0])
# what the second test used
fs=np.arange(51,166); q=np.array([-.10-lip(f,0)[1] for f in fs]); w=np.exp(-(np.arange(-8,9)/3.2)**2); L2=np.convolve(np.pad(q,8,mode='edge'),w/w.sum(),'valid')
print("first test  (64 and 99 good, 80 and 113 too deep): picture, lip, lowest chin, front (cm)"); print([(f,*[round(v*100) for v in lip(f,ride(f))]) for f in (64,80,99,113,130,146)])
print("second test (80, 92, 136 a bit high)"); print([(f,*[round(v*100) for v in lip(f,L2[f-51])]) for f in (64,80,92,104,113,122,136,150,157,162)])
for tgt in (.12,.15):
    q=np.array([tgt-lip(f,0)[0] for f in fs]); L=np.convolve(np.pad(q,8,mode='edge'),w/w.sum(),'valid'); print("lip at",tgt,[(f,round(float(L[f-51]),2),*[round(v*100) for v in lip(f,L[f-51])]) for f in (52,64,80,92,99,104,113,122,136,150,153,157,162,165)], "fastest move cm per picture",round(float(abs(np.diff(L)).max()*100),1))
