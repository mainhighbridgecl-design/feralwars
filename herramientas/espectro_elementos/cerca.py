import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
from PIL import Image, ImageDraw
def hoja(elem, salida, carpeta=os.environ.get('VARIANTES', '.')):
    e=Escena(f'{carpeta}/Demo_{elem}.glb')
    vistas=[('Idle_loop',1.0,camara(giro=-0.25,altura=0.22,distancia=2.5,foco=(0,0.95,0))),
            ('Amenaza',1.0,camara(giro=0.6,altura=0.25,distancia=2.7,foco=(0,0.95,0))),
            ('Toque_de_la_muerte',1.62,camara(giro=-1.18,foco=(0,0.84,0.45),distancia=3.0)),
            ('Orbe_de_tormenta',1.85,camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13))),
            ('Toque_de_la_muerte',1.3,camara(giro=-1.18,foco=(0,0.84,0.45),distancia=3.0)),
            ('Drenaje_vital',2.1,camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13)))]
    W,H=640,600
    o=Image.new('RGB',(W*3,H*2))
    for k,(an,t,cam) in enumerate(vistas):
        im=Image.fromarray(render(e,e.pose(an,t),W=W,H=H,cam=cam))
        ImageDraw.Draw(im).text((8,8),f'{elem} {an} {t}',fill=(255,255,255))
        o.paste(im,((k%3)*W,(k//3)*H))
    o.save(salida)
if __name__=='__main__':
    hoja(sys.argv[1], sys.argv[2], *(sys.argv[3:4]))
