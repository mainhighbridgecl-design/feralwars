import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import elementos as E
from PIL import Image, ImageDraw, ImageFont
FC='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
FM='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(p,s,w=600):
    f=ImageFont.truetype(p,s)
    if 'Montserrat' in p:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
W,H,FPS=1280,720,30
VARIANTES = '.'
def tono(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def segmentos(e):
    c=E.ELEMENTOS[e]
    return [('Amenaza','AMENAZA',2.0,camara(giro=-0.32,altura=0.31,distancia=3.15)),
            ('Toque_de_la_muerte','TOQUE DE LA MUERTE',2.6,camara(giro=-1.18,altura=0.31,distancia=3.15,foco=(0,0.84,0.45))),
            ('Orbe_de_tormenta',c['orbe'].upper(),3.0,camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13)))]
def escena(e, salida):
    c=E.ELEMENTOS[e]
    esc=Escena(os.path.join(VARIANTES, f'Demo_{e}.glb'))
    tmp=salida.replace('.mp4','.tmp.mp4')
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                        '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    f1=F(FC,34); f2=F(FM,17); f3=F(FM,20,700)
    for an,etq,dur,cam in segmentos(e):
        n=int(round(dur*FPS))
        for k in range(n):
            t=k/FPS
            im=Image.fromarray(render(esc,esc.pose(an,t),W=W,H=H,cam=cam))
            d=ImageDraw.Draw(im)
            d.text((40,34),c['nombre'],font=f1,fill=(240,243,250))
            d.text((42,80),e.replace('_',' ').upper(),font=f2,fill=tono(c['luz']))
            d.text((40,H-58),etq,font=f3,fill=(245,247,252))
            p.stdin.write(im.tobytes())
    p.stdin.close(); r=p.wait()
    if r==0: os.replace(tmp,salida)
    return r
if __name__=='__main__':
    # uso: python3 video.py <carpeta con las variantes> <carpeta de salida> Elemento ...
    VARIANTES = sys.argv[1]
    for e in sys.argv[3:]:
        print(e, escena(e, os.path.join(sys.argv[2], f'seg_{e}.mp4')), flush=True)
