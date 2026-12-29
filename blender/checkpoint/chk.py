import sys, numpy as np, finish3 as F, os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
s=int(sys.argv[1]); fs=[int(x) for x in sys.argv[3:]]; V=F.read(os.path.join(F.HERE,F.SHOTS[s][2]),1080,1920)
ims=[Image.fromarray(F.frame(s,f,V[F.pick(s,f)-1])).resize((360,640),1) for f in fs]
c=min(len(ims),7); S=Image.new("RGB",(360*c,640*((len(ims)+c-1)//c))); [S.paste(x,(360*(i%c),640*(i//c))) for i,x in enumerate(ims)]; S.save(sys.argv[2])
