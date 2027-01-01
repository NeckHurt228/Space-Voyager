import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,WORK); import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from lip import *
fs=np.arange(51,166)
def run(top,low,sig,lead):
    o=[chin.sm(24,40,chin.jaw(f)) for f in fs]; q=np.array([top+(low-top)*o[i]-lip(f,0)[0] for i,f in enumerate(fs)]); q=np.array([max(q[i:i+lead+1]) if fs[i]>=146 else q[i] for i in range(len(q))]); w=np.exp(-(np.arange(-8,9)/sig)**2); L=np.convolve(np.pad(q,8,mode='edge'),w/w.sum(),'valid'); R=np.array([lip(f,L[i]) for i,f in enumerate(fs)])*100; h=fs<149
    print(f"top {top} low {low} sig {sig} lead {lead}: holding lip {R[h,0].min():.0f}..{R[h,0].max():.0f}, lowest chin {R[h,1].min():.0f}..{R[h,1].max():.0f}, front {R[h,2].min():.0f}..{R[h,2].max():.0f} | spit", [(int(f),round(R[i,0]),round(R[i,2])) for i,f in enumerate(fs) if f>=149 and f%2], "fastest %.1f cm"%(abs(np.diff(L)).max()*100))
for a in ((.19,.05,2.4,1),(.19,.05,2.0,1),(.19,.07,2.4,1),(.19,.05,2.4,2)): run(*a)
