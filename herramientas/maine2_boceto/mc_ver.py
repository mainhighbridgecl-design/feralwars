"""La cámara de las láminas del rediseño del Maine Coon: tris() saca los triángulos del modelo en reposo y foto() los fotografía sobre el piso lila (con foto.py, sin Godot)."""
import os, sys, tempfile; os.environ.setdefault('OMP_NUM_THREADS', '2')
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); RAIZ = os.path.dirname(HERR); sys.path[:0] = [AQUI, HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
TMP = os.path.join(tempfile.gettempdir(), 'maine2_boceto') + '/'; os.makedirs(TMP, exist_ok=True)
import time, math
import numpy as np, foto as F
from PIL import Image
def tris(m,va,sin=()):
    """triángulos en reposo de lo que se ve con ese conjunto de ranuras"""
    T,Co,Em,Me=[],[],[],[]
    for n in m.orden:
        if n in sin or m.piezas[n]['escala']<.5: continue
        for c in m.piezas[n]['caras']:
            p,_,co,mt=c[:4]; r=mt.split('|')[1] if '|' in mt else ''
            if r not in va: continue
            q=m.mats[mt]; e=np.array(q['emis'],float)*q['fuerza'] if q['emis'] is not None else np.zeros(3); co=np.asarray(co)[:3]*np.array(q['base'])[:3]
            for a in range(1,len(p)-1): T.append((p[0],p[a],p[a+1])); Co.append(co); Em.append(e); Me.append(1. if q['met']>=.3 else .30 if mt.startswith('Acero') else 0.)
    return tuple(np.array(x,np.float32) for x in (T,Co,Em,Me))
def hx(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
L=F.luz; AM=dict(luces=[L(-34,44,'fff4e6',1.95,True,espec=.4,deja=.12),L(150,34,'ffe0c0',1.2,solo=True,espec=.4),L(66,14,'e2dcff',.95,solo=True)],cielo='d6d8f6',cielo_e=.66,suelo='9a8fb8',suelo_e=.48,borde='ffffff',borde_e=.22,refleja='f2f2ff',refleja_e=1.0)
def piso():
    X=np.arange(-14,14.1,2); Z=np.arange(-60,6.1,2); T=[]
    for x0,x1 in zip(X[:-1],X[1:]):
        for z0,z1 in zip(Z[:-1],Z[1:]): T+= [[(x0,0,z0),(x0,0,z1),(x1,0,z1)],[(x0,0,z0),(x1,0,z1),(x1,0,z0)]]
    n=len(T); return np.array(T,np.float32),np.tile(hx('5a5288')*.8,(n,1)).astype(np.float32),np.zeros((n,3),np.float32),np.zeros(n,np.float32)
fo=lambda d: hx('4a4276')*(1-np.clip(d[:,1:2]*2+.4,0,1))*.75+hx('2a2450')*np.clip(d[:,1:2]*2+.4,0,1)*.8
PISO=piso()
def foto(t,giro,alto,cy,W,Hh,cx=0,alt=4,ss=1,esc=1.0,radio=2.4):
    DI=16.; fov=math.degrees(2*math.atan(alto/2/DI)); return F.foto([(PISO,0),(F.pon(t,giro,esc,(-cx,0,0)),1)],dict(giro=0,alt=alt,dist=DI,mira=(0,cy,0),fov=fov),W,Hh,AM,ss=ss,fondo=fo,centro=(0,1,0),radio=radio,glow=.35,satura=1.08,contraste=1.05)
DESNUDO={'','sin_armadura','sin_pantalones','sin_zapatos','sin_casco','sin_arma','var_mordida','var_cicatriz'}
