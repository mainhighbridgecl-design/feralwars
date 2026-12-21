import os
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')   # carpeta con src/Godot (original), v3/ (modelos), salida/audio_*
import sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx
from PIL import Image, ImageDraw
CTX = E2.Ctx(BASE + '/src/Godot/Demo.glb')
ANCLAS = vfx.anclas_cuerpo(CTX)
CAM_TOQUE=camara(giro=-1.18,altura=0.31,distancia=3.15,foco=(0,0.84,0.45))
CAM_LADO=camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13))
CAM_FRENTE=camara(giro=-0.3,altura=0.25,distancia=2.9,foco=(0,0.95,0))
def cuadro(elem, an, t, cam, W=640, H=480):
    esc=Escena(f'{BASE}/v3/Demo_{elem}.glb')
    sim=vfx.Simulador(esc, vfx.efectos_de(elem, ANCLAS)); sim.fijar(an)
    m=esc.pose(an,t); P,planos=sim.particulas(t); L=sim.luces(t)
    return Image.fromarray(render(esc,m,W=W,H=H,cam=cam,particulas=P,planos=planos,luces=L)), len(P['pos'])
if __name__=='__main__':
    elem=sys.argv[1]
    t0=time.time()
    vistas=[('Idle_loop',1.2,CAM_FRENTE),('Toque_de_la_muerte',1.35,CAM_TOQUE),('Toque_de_la_muerte',1.75,CAM_TOQUE),
            ('Orbe_de_tormenta',1.9,CAM_LADO),('Drenaje_vital',2.2,CAM_LADO),('Amenaza',1.0,CAM_FRENTE)]
    o=Image.new('RGB',(640*3,480*2))
    for k,(an,t,cam) in enumerate(vistas):
        im,n=cuadro(elem,an,t,cam); ImageDraw.Draw(im).text((6,6),f'{an} {t} p={n}',fill=(255,255,255)); o.paste(im,((k%3)*640,(k//3)*480))
    o.save(f'{BASE}/vfx_{elem}.png'); print(round(time.time()-t0,1),'s')
