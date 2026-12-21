"""Video corto de habilidades de los espectros v2: toque (con prisión), orbe y drenaje, con gotas que caen."""
import sys, os, math, subprocess, zlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2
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
CAM_TOQUE=camara(giro=-1.18,altura=0.31,distancia=3.15,foco=(0,0.84,0.45))
CAM_LADO=camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13))
def segmentos(e):
    c=E2.ELEMENTOS2[e]
    return [('Toque_de_la_muerte',0.6,2.6,CAM_TOQUE,'TOQUE DE LA MUERTE  ·  deja «%s»'%c['estado']),
            ('Orbe_de_tormenta',0.4,2.8,CAM_LADO,c['orbe'].upper()),
            ('Drenaje_vital',0.8,3.4,CAM_LADO,'DRENAJE VITAL')]
def tono(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))

class Goteo:
    """Imita lo que hará el script en Godot: cada gota nace en una punta y cae (o sube)."""
    def __init__(self, esc, cfg):
        n=[x['name'] for x in esc.nodos]
        self.gotas=[i for i,x in enumerate(n) if x.startswith('Gota')]
        self.puntas=[i for i,x in enumerate(n) if x.startswith('Goteo_')]
        self.tipo=cfg['goteo']['caida'] if cfg.get('goteo') else None
        r=np.random.default_rng(5)
        self.off=r.uniform(0,3,len(self.gotas)); self.T={'gota':0.85,'hoja':2.6,'nieve':3.0,'sube':1.7}.get(self.tipo,1.0)
        self.T=self.T*r.uniform(0.85,1.15,len(self.gotas))
        self.cache={}
    def pose(self, esc, an, t):
        k=round(t*FPS)
        if k not in self.cache: self.cache[k]=esc.pose(an, max(0.0,t))
        return self.cache[k]
    def aplicar(self, esc, mundo, an, t0, t):
        if not self.tipo: return
        tau=t-t0
        for k,gi in enumerate(self.gotas):
            T=self.T[k]; x=tau+self.off[k]; ciclo=math.floor(x/T); fase=x-ciclo*T
            punta=self.puntas[(ciclo*7+k)%len(self.puntas)]
            p0=self.pose(esc,an,t0+tau-fase)[punta][:3,3].copy()
            M=np.eye(4)
            if self.tipo=='gota':
                y=p0[1]-0.5*5.0*fase*fase; s=min(1.0,fase/0.08)
                if y<0.02: s=0.0
                M[:3,3]=[p0[0],y,p0[2]]
            elif self.tipo in ('hoja','nieve'):
                v=0.32 if self.tipo=='hoja' else 0.25
                y=p0[1]-v*fase; s=min(1.0,fase/0.2)*(0.0 if y<0.02 else 1.0)
                a=fase*2.2+k
                M[:3,:3]=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
                M[:3,3]=[p0[0]+math.sin(fase*2.5+k)*0.06,y,p0[2]+math.cos(fase*2.1+k)*0.05]
            else:
                y=p0[1]+0.33*fase; s=max(0.0,1-fase/T)
                M[:3,3]=[p0[0]+math.sin(fase*3+k)*0.03,y,p0[2]]
            M[:3,:3]*=s
            mundo[gi]=M

def parpadeo(esc, base, t):
    """Las llamas y brasas laten un poco (en Godot lo hace el script con la energía de emisión)."""
    for i,m in enumerate(esc.j['materials']):
        if i in base:
            m['extensions']['KHR_materials_emissive_strength']['emissiveStrength']=base[i]*(0.82+0.18*math.sin(t*17+i)+0.1*math.sin(t*31+2*i))

def escena(e, salida):
    c=E2.ELEMENTOS2[e]
    esc=Escena(os.path.join(os.environ.get('VARIANTES', '.'), f'Demo_{e}.glb'))
    got=Goteo(esc,c)
    base={i:m['extensions']['KHR_materials_emissive_strength']['emissiveStrength'] for i,m in enumerate(esc.j['materials'])
          if m['name'].startswith(('Llama','Lava','Grieta','Polen','Destello'))}
    tmp=salida.replace('.mp4','.tmp.mp4')
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                        '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    f1=F(FC,34); f2=F(FM,17); f3=F(FM,20,700)
    for an,t0,t1,cam,etq in segmentos(e):
        got.cache={}
        n=int(round((t1-t0)*FPS))
        for k in range(n):
            t=t0+k/FPS
            mundo=esc.pose(an,t)
            got.aplicar(esc,mundo,an,t0,t)
            parpadeo(esc,base,t)
            im=Image.fromarray(render(esc,mundo,W=W,H=H,cam=cam))
            d=ImageDraw.Draw(im)
            d.text((40,34),c['nombre'],font=f1,fill=(240,243,250))
            d.text((42,80),e.replace('_',' ').upper(),font=f2,fill=tono(c['luz']))
            d.text((40,H-58),etq,font=f3,fill=(245,247,252))
            p.stdin.write(im.tobytes())
    p.stdin.close(); r=p.wait()
    if r==0: os.replace(tmp,salida)
    return r
if __name__=='__main__':
    for e in sys.argv[1:]:
        print(e, escena(e, os.path.join(os.environ.get('SALIDA', '.'), f'seg_{e}.mp4')), flush=True)
