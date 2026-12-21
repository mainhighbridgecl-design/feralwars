import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2
from PIL import Image, ImageDraw, ImageFont
FC='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
FM='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(p,s):
    f=ImageFont.truetype(p,s)
    if 'Montserrat' in p:
        try: f.set_variation_by_axes([600])
        except Exception: pass
    return f
LISTA=[('Electrico','Espectro de Tormenta','Eléctrico','4bcfff',os.environ.get('ORIGINAL', '.')+'/')]
for e,c in E2.ELEMENTOS2.items():
    LISTA.append((e,c['nombre'],e.replace('_',' '),c['luz'],os.environ.get('VARIANTES', '.')+'/'))
def ruta(base,carp,e,demo=False):
    if e=='Electrico': return carp+('Demo.glb' if demo else 'Espectro.glb')
    return carp+(f'Demo_{e}.glb' if demo else f'Espectro_{e}.glb')
def tono(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def claro(h, f=0.45):
    c=tono(h); return tuple(int(x+(255-x)*f) for x in c)
def lamina_frente(salida, anim='Amenaza', t=1.0):
    W,H=480,560; cab=110; pie=78
    out=Image.new('RGB',(W*4,cab+(H+pie)*2),(24,31,44)); d=ImageDraw.Draw(out)
    d.text((W*2,46),'ESPECTRO · UNA VERSIÓN POR ELEMENTO',font=F(FC,46),fill=(236,240,248),anchor='mm')
    d.text((W*2,88),'Mismo cuerpo y las mismas 15 animaciones · cada uno hecho de su elemento',font=F(FM,20),fill=(160,176,204),anchor='mm')
    for k,(e,nom,etq,luz,carp) in enumerate(LISTA):
        esc=Escena(ruta(e,carp,e))
        im=Image.fromarray(render(esc,esc.pose(anim,t),W=W,H=H,cam=camara(distancia=3.0)))
        x=(k%4)*W; y=cab+(k//4)*(H+pie)
        out.paste(im,(x,y))
        d.rectangle([x,y+H,x+W,y+H+pie],fill=(18,23,33))
        d.rectangle([x,y+H,x+W,y+H+4],fill=tono(luz))
        d.text((x+W//2,y+H+30),nom,font=F(FC,30),fill=(240,242,248),anchor='mm')
        d.text((x+W//2,y+H+60),etq.upper() + ('  ·  ORIGINAL' if e=='Electrico' else ''),font=F(FM,18),fill=claro(luz),anchor='mm')
    out.save(salida, quality=92)
def lamina_detalles(salida):
    W,H=480,520; cab=96; pie=70
    out=Image.new('RGB',(W*4,cab+(H+pie)*2),(24,31,44)); d=ImageDraw.Draw(out)
    d.text((W*2,46),'DE CERCA',font=F(FC,44),fill=(236,240,248),anchor='mm')
    for k,(e,nom,etq,luz,carp) in enumerate(LISTA):
        esc=Escena(ruta(e,carp,e))
        im=Image.fromarray(render(esc,esc.pose('Idle_loop',1.0),W=W,H=H,cam=camara(giro=-0.45,altura=0.18,distancia=1.75,foco=(0,1.12,0)),sombra=False))
        x=(k%4)*W; y=cab+(k//4)*(H+pie)
        out.paste(im,(x,y))
        d.rectangle([x,y+H,x+W,y+H+pie],fill=(18,23,33)); d.rectangle([x,y+H,x+W,y+H+4],fill=tono(luz))
        d.text((x+W//2,y+H+26),nom,font=F(FC,28),fill=(240,242,248),anchor='mm')
        d.text((x+W//2,y+H+54),DETALLE.get(e,''),font=F(FM,15),fill=claro(luz),anchor='mm')
    out.save(salida, quality=92)
DETALLE={'Electrico':'rayos y esquirlas moradas','Fuego':'roca con lava, llamas y lava que gotea','Agua':'cuerpo mojado que gotea y charco',
         'Hielo':'cristales, carámbanos y escarcha','Naturaleza':'corteza, musgo, ramas, hojas y flores','Luz':'halo, rayos de sol, oro y sello',
         'Oscuridad':'cuernos, grietas rojas, sangre y cadenas','Sin_elemento':'fantasma pálido, jirones y ectoplasma'}
def lamina_ataques(salida):
    cw,ch=470,330; izq=250; cab=96
    cols=[('Toque de la muerte','Toque_de_la_muerte',1.62,camara(giro=-1.18,foco=(0,0.84,0.45),distancia=3.0)),
          ('Orbe','Orbe_de_tormenta',1.85,camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13))),
          ('Drenaje vital','Drenaje_vital',2.1,camara(giro=-1.42,altura=0.16,distancia=4.15,foco=(0,0.84,1.13)))]
    out=Image.new('RGB',(izq+cw*3,cab+ch*len(LISTA)),(24,31,44)); d=ImageDraw.Draw(out)
    d.text(((izq+cw*3)//2,38),'ATAQUES DE CADA ESPECTRO',font=F(FC,40),fill=(236,240,248),anchor='mm')
    for c,(tit,_,_,_) in enumerate(cols):
        d.text((izq+cw*c+cw//2,78),tit.upper(),font=F(FM,19),fill=(160,176,204),anchor='mm')
    for r,(e,nom,etq,luz,carp) in enumerate(LISTA):
        esc=Escena(ruta(e,carp,e,demo=True))
        y=cab+r*ch
        d.rectangle([0,y,izq,y+ch],fill=(18,23,33)); d.rectangle([izq-4,y,izq,y+ch],fill=tono(luz))
        d.text((20,y+ch//2-28),nom.replace('Espectro ','Espectro\n'),font=F(FC,28),fill=(240,242,248),anchor='la')
        orb=E2.ELEMENTOS2[e]['orbe'] if e!='Electrico' else 'Orbe de tormenta'
        est=E2.ELEMENTOS2[e]['estado'] if e!='Electrico' else 'Congelado'
        d.text((20,y+ch//2+44),etq.upper(),font=F(FM,17),fill=claro(luz))
        d.text((20,y+ch//2+72),orb,font=F(FM,15),fill=(170,180,198))
        d.text((20,y+ch//2+94),f'deja «{est}»',font=F(FM,15),fill=(170,180,198))
        for c,(tit,an,t,cam) in enumerate(cols):
            im=Image.fromarray(render(esc,esc.pose(an,t),W=cw,H=ch,cam=cam))
            out.paste(im,(izq+c*cw,y))
    out.save(salida, quality=92)
if __name__=='__main__':
    lamina_frente(os.environ.get('VARIANTES', '.')+'/espectros_por_elemento.jpg')
    lamina_detalles(os.environ.get('VARIANTES', '.')+'/espectros_de_cerca.jpg')
    lamina_ataques(os.environ.get('VARIANTES', '.')+'/espectros_ataques.jpg')
