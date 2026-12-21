import os
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')   # carpeta con src/Godot (original), v4/ (modelos), salida/audio_*
import sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx
from PIL import Image, ImageDraw
CTX = E2.Ctx(BASE + '/src/Godot/Demo.glb')
ANCLAS = vfx.anclas_cuerpo(CTX)
CAM_TOQUE=camara(giro=-1.18,altura=0.31,distancia=3.15,foco=(0,0.84,0.45))
CAM_LADO=camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13))
W,H=560,380
if __name__=='__main__':
    elem=sys.argv[1]; modelos=sys.argv[2] if len(sys.argv)>2 else BASE + '/v4'
    t0=time.time()
    esc=Escena(f'{modelos}/Demo_{elem}.glb')
    sim=vfx.Simulador(esc, vfx.efectos_de(elem, ANCLAS))
    vistas=[('Toque_de_la_muerte',1.05,CAM_TOQUE),('Toque_de_la_muerte',1.3,CAM_TOQUE),('Toque_de_la_muerte',1.42,CAM_TOQUE),('Toque_de_la_muerte',1.85,CAM_TOQUE),
            ('Toque_de_la_muerte',2.25,CAM_TOQUE),('Toque_de_la_muerte',2.5,CAM_TOQUE),('Orbe_de_tormenta',1.7,CAM_LADO),('Orbe_de_tormenta',2.3,CAM_LADO),
            ('Drenaje_vital',2.3,CAM_LADO)]
    o=Image.new('RGB',(W*3,H*3))
    for k,(an,t,cam) in enumerate(vistas):
        sim.fijar(an); sim.cache={}
        m=esc.pose(an,t); P,planos=sim.particulas(t); L=sim.luces(t)
        im=Image.fromarray(render(esc,m,W=W,H=H,cam=cam,particulas=P,planos=planos,luces=L))
        ImageDraw.Draw(im).text((6,6),f'{an} {t} p={len(P["pos"])} q={len(planos)}',fill=(255,255,255)); o.paste(im,((k%3)*W,(k//3)*H))
    o.save(f'{BASE}/toque_{elem}.jpg', quality=90); print(elem, round(time.time()-t0,1),'s')
