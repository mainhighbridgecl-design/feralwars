"""Tiras de cuadros para revisar: python3 tira.py salida.jpg cam clip:t0,t1,... [clip:...]"""
import sys, pickle, time, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from set3d import *; from esmeralda_huesos import *; import esmeralda_clips as C
W,H=480,300; sc=limpio(W,H,3); M=materiales(); g=pickle.load(open('/tmp/esm_g.pkl','rb')); A=Actor(); piv=np.array([A.p[n] for n in A.NOM]); LUZ=dict(cuerpo=0,piel=0,gemas=.3,corazon=1.3,costura=.5,ojos=None,vela=.03); MB={k:MallaB(k,g[k],M[k],k in('vela','ojos'),LUZ[k]) for k in g}
P=np.array([(-60,0,-60),(60,0,-60),(60,0,60),(-60,0,60)],float); malla_fija('piso',P,[(0,2,1),(0,3,2)],simple('p',(.16,.17,.20),.8)); fondo([(0,(.1,.1,.1)),(.5,(.55,.58,.62)),(1,(.25,.35,.5))],1.1); sol('clave',(-.6,.75,.75),(1,.94,.86),3.2)
CAMS=dict(t=((10,3.5,15),(0,3,.8),44), l=((21,3.5,1),(0,3,1),38), f=((0,4,19),(0,3.2,0),42), i=((-10,3.5,15),(0,3,.8),44), a=((5,20,10),(0,2,1),46), e=((-7,2.5,-1),(-1,1.2,3),50), w=((19,6,23),(0,4.5,2),50), c=((-1,3.2,12.5),(-1.5,1.6,3),36), b=((9,1.0,2.5),(0,2.3,.6),30), v=((14,3.5,13),(0,7.6,-.5),56), h=((4,4.6,10.5),(0,4.4,4.6),34))
from PIL import Image, ImageDraw
I=[]
for it in sys.argv[3:]:
    n,ts=it.split(':')[:2]; cam=it.split(':')[2] if it.count(':')>1 else sys.argv[2]; dur,bu,f=C.CLIPS[n]; ts=[float(x) for x in ts.split(',')] if ',' in ts else list(np.linspace(0,dur*(1 if not bu else 1-1/int(ts)),int(ts)))
    R,X=A.hornea(f,dur+.05,30,.5)
    for t in ts:
        i=min(len(R)-1,int(round(t*30))); 
        for k in g: MB[k].pon(viste(g[k],R[i],X[i],piv))
        camara(*CAMS[cam]); im,_=dispara(); o=(srgb(tono_cine(im))*255).astype(np.uint8); q=Image.fromarray(o); ImageDraw.Draw(q).text((6,4),f'{n} {t:.2f}',fill=(255,255,255)); I.append(q)
k=4; q=Image.new('RGB',(W*k,H*((len(I)+k-1)//k))); [q.paste(x,((i%k)*W,(i//k)*H)) for i,x in enumerate(I)]; q.save(sys.argv[1],quality=88)
