import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,pickle,numpy as np; sys.path.insert(0,DUCKS); import joints
s=sys.argv[1]; d=pickle.load(open(WORK + f'/pose/{s}.pkl','rb'))
for n in d:
    if not(isinstance(d[n],dict) and 'Q' in d[n]): continue
    H=joints.Body(d[n]); Q=d[n]['Q']; Q={f:(q if isinstance(q,(tuple,list)) else (q,)) for f,q in Q.items()}
    for (a,b),v in joints.cross(H,Q).items():
        f=np.array(sorted(v)); g=np.split(f,np.nonzero(np.diff(f)>1)[0]+1); g=[q for q in g if max(v[i] for i in q)>6]
        if g: print(s,n,a,'through',b,'|',', '.join(f'{q[0]}-{q[-1]} ({max(v[i] for i in q)} mm)' for q in g))
