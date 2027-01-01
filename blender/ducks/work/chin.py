"""how high is the shark's chin above the water while he holds the ducks (pictures 51 to 165 of s8)?  chin.py [drop]"""
import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math, sys
sys.path.insert(0,DUCKS); rad=math.radians
W=[(.075,6.1,20,0.),(.055,4.3,65,1.7),(.045,3.1,-25,4.1),(.026,1.9,100,2.2),(.020,1.35,10,5.0),(.012,.95,-60,.7)]
def sm(p,q,x): u=min(1.,max(0.,(x-p)/(q-p))); return u*u*(3-2*u)
bell=lambda c,w,x: math.exp(-((x-c)/w)**2)
LEAP,BITE,SQ0,FEAR,SPIT,FLEE=15,29,58,114,152,170; K=1.15; DROP=float(sys.argv[1]) if len(sys.argv)>1 else 0.
def seaz(x,y,f):
    t=f/30+14.; z=0*x
    for h,l,d,p in W: k=2*math.pi/l; w=math.sqrt(9.81*k)*.8; z=z+h*np.sin(k*(x*math.cos(rad(d))+y*math.sin(rad(d)))-w*t+p)
    for f0,h,cx,cy in ((BITE,.16,2.6,-.4),):
        q=(f-f0)/30; r=np.hypot(x-cx,y-cy)
        if q>0: b=max(1.,h*3.); fr=1.9*q*b**.5; z=z+h*np.exp(-((r-fr)/((.35+.35*q)*b))**2)*math.exp(-q*.9)*np.cos((r-fr)*2*math.pi/(.75*b))*np.minimum(1,r/(.25*b))
    return z
def R(ax,d): c,s=math.cos(rad(d)),math.sin(rad(d)); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def pose(f,drop):
    shake=(6*math.sin((f-BITE)*1.35)*math.exp(-max(0,f-BITE-12)*.12)) if f<SQ0+6 else 0; tr=sm(SQ0,SQ0+10,f)*(1-sm(SPIT-2,SPIT,f)); v=.012*tr; g=sm(FEAR,FEAR+14,f)
    x,y,z=2.50+v*math.sin(f*2.3)+.55*g,-.98+.40*g,.44-drop+.06*g+.02*math.sin(f*.15)+v*math.sin(f*2.9); M=R('z',248+shake+3*math.sin(f*.07))@R('y',-(17+5*sm(FEAR,FEAR+12,f)-12*bell(SPIT+5,6,f)))@R('x',3*math.sin(f*.09)); return M,np.array([x,y,z])-M@np.array([1.45*K,0,-.10*K])
def jaw(f):
    k=[(BITE+8,7),(BITE+20,21),(SPIT-8,20),(SPIT-3,12),(SPIT+1,46),(SPIT+14,44),(FLEE+3,7)]; b=float(np.interp(f,*zip(*k))); return b+2.6*math.sin(f*1.9)*sm(SQ0,SQ0+6,f)*(1-sm(SPIT-6,SPIT-2,f))
ST=np.array([(-2.35,.035,.05,.05,.16),(-2.0,.07,.10,.09,.12),(-1.5,.16,.19,.17,.06),(-.9,.30,.33,.30,.02),(-.2,.43,.47,.43,0),(.4,.50,.55,.48,0),(.85,.515,.56,.46,0),(1.2,.505,.52,.42,.01),(1.5,.465,.45,.36,.03),(1.75,.405,.37,.29,.05),(1.95,.315,.29,.21,.08),(2.0,.29,.27,.19,.09)])
def body(f,drop):
    """the lower outline: belly (fixed) and lower jaw (turned)"""
    M,o=pose(f,drop); th=np.linspace(math.pi,2*math.pi,25); xs=np.linspace(-.9,2.0,59); w,t,d,zm=(np.interp(xs,ST[:,0],ST[:,i]) for i in (1,2,3,4)); jw=xs>=.82
    tip=np.where(jw,np.sqrt(np.maximum(.0009,1-(np.maximum(0,xs-1.62)/.385)**2)),1); w=w*np.where(jw,.9*tip,1); d=d*np.where(jw,.25+.75*tip,1)
    P=np.stack([np.repeat(xs[:,None],25,1),w[:,None]*np.cos(th),zm[:,None]+d[:,None]*np.sin(th)],-1); q=P[jw]-np.array([.92,0,-.10]); P[jw]=q@R('y',jaw(f)).T+np.array([.92,0,-.10]); return (P*K)@M.T+o,xs
if __name__=="__main__":
    print("picture  chin above water (cm)   the water line crosses his underside at x (head front = 2.0, throat = .9)")
    for f in range(56,168,6):
        P,xs=body(f,DROP); h=P[...,2]-seaz(P[...,0],P[...,1],f); low=h.min(1); k=xs>1.3; wet=xs[low<0]
        print(f, "front %.0f  lowest of the jaw %.0f"%(low[-8:].min()*100,low[xs>=.9].min()*100), "| wet up to x=%.2f"%(wet.max() if len(wet) else -9))
