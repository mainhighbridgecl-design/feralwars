import os
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')
import sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx
from PIL import Image, ImageDraw
CTX = E2.Ctx(BASE + '/src/Godot/Demo.glb'); A = vfx.anclas_cuerpo(CTX)
CAM_TOQUE=camara(giro=-1.18,altura=0.31,distancia=3.15,foco=(0,0.84,0.45))
CAM_LADO=camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13))
CAM_RAYO=camara(giro=-1.42,altura=0.18,distancia=5.4,foco=(0,0.8,2.0))
W,H=560,380
grupos={'toque':[('Toque_de_la_muerte',t,CAM_TOQUE) for t in (1.0,1.33,1.6,2.3,3.0,3.31,3.36,3.48,3.68)],
        'orbe':[('Burbuja_abisal',t,CAM_LADO) for t in (0.8,1.5,2.2,2.45,2.55,2.66,2.75,2.95,3.3)],
        'rayo':[('Canon_de_marea',t,CAM_RAYO) for t in (0.6,1.0,1.15,2.0,3.5,4.7,4.9,5.15,5.45)]}
if __name__=='__main__':
    esc=Escena(BASE + '/v5/Demo_Agua.glb'); sim=vfx.Simulador(esc, vfx.efectos_de('Agua',A,version=5))
    for g in sys.argv[1:]:
        t0=time.time(); o=Image.new('RGB',(W*3,H*3))
        for k,(an,t,cam) in enumerate(grupos[g]):
            sim.fijar(an); sim.cache={}
            m=esc.pose(an,t); P,pl=sim.particulas(t); L=sim.luces(t)
            im=Image.fromarray(render(esc,m,W=W,H=H,cam=cam,particulas=P,planos=pl,luces=L))
            ImageDraw.Draw(im).text((6,6),f'{an} {t} p={len(P["pos"])} q={len(pl)}',fill=(255,255,255)); o.paste(im,((k%3)*W,(k//3)*H))
        o.save(f'{BASE}/marea_{g}.jpg', quality=90); print(g, round(time.time()-t0,1),'s')
