"""lamina.py [poster] [lamina] : arma el póster y la lámina con las tomas de /tmp/lobo/L"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, sys
D='/tmp/lobo/L/'; FU='/tmp/lobo/fuentes/'; C9=FU+'cinzel-latin-900-normal.ttf'; C7=FU+'cinzel-latin-700-normal.ttf'; MO='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def mo(t,w=600): f=ImageFont.truetype(MO,t); f.set_variation_by_axes([w]); return f
F=lambda p,t: ImageFont.truetype(p,t); NI=((255,246,232),(214,36,46),(38,6,18))
def titulo(im,xy,txt,fu,c0=NI[0],c1=NI[1],borde=NI[2],g=8,ancla='mm',sombra=14,corte=.42):
    """Letras de nieve que se van tiñendo de rojo, con borde oscuro y sombra."""
    W,H=im.size; m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); d.text(xy,txt,font=fu,fill=255,anchor=ancla); b=Image.new('L',(W,H),0); ImageDraw.Draw(b).text(xy,txt,font=fu,fill=255,anchor=ancla,stroke_width=g); s=b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((6,8,24),(0,sombra//2),s.point(lambda v:int(v*.75))); im.paste(borde,(0,0),b); y0,y1=m.getbbox()[1],m.getbbox()[3]; gr=Image.new('RGB',(1,y1-y0))
    for i in range(y1-y0): t=max(0,(i/max(1,y1-y0-1)-corte)/(1-corte)); gr.putpixel((0,i),tuple(int(a*(1-t)+q*t) for a,q in zip(c0,c1)))
    G=Image.new('RGB',(W,H)); G.paste(gr.resize((W,y1-y0)),(0,y0)); im.paste(G,(0,0),m)
def poster():
    im=Image.open(D+'poster.png').convert('RGB'); W,H=im.size; a=np.asarray(im).astype(np.float32); y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; a*=1-.34*np.clip((.24-y)/.24,0,1)-.62*np.clip((y-.84)/.16,0,1); im=Image.fromarray(a.clip(0,255).astype('uint8')); k=W/1600
    titulo(im,(W//2,int(158*k)),'LOBO FEROZ',F(C9,int(214*k)),g=int(11*k),sombra=int(18*k)); titulo(im,(W//2,int(306*k)),'el de todos los cuentos, y esta vez ganó',F(C7,int(50*k)),(255,250,240),(226,232,250),g=int(5*k),sombra=int(10*k),corte=0)
    d=ImageDraw.Draw(im); d.text((W//2,H-int(66*k)),'MINIJEFE  ·  NIVEL 19  ·  DOS GATOS DE ALTO',font=mo(int(40*k),700),fill=(235,240,255),anchor='mm'); im.save('/tmp/lobo/Lobo_Feroz_1_Poster.jpg',quality=92); print(im.size)
FO,TX,OR=(16,20,38),(232,236,246),(255,128,112)
def caja(o,im,x,y,w,h,tit,txt=None,r=18,alto=0):
    q=im.convert('RGB'); e=max(w/q.width,h/q.height); q=q.resize((round(q.width*e),round(q.height*e)),Image.LANCZOS); q=q.crop(((q.width-w)//2,(q.height-h)//2,(q.width-w)//2+w,(q.height-h)//2+h)); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); o.paste(q,(x,y),m); d=ImageDraw.Draw(o); d.rounded_rectangle((x,y,x+w-1,y+h-1),r,outline=(188,52,60),width=3)
    if tit:
        hh=alto or (104 if txt else 58); g=Image.new('RGBA',(w,hh+40),(0,0,0,0)); gd=ImageDraw.Draw(g)
        for i in range(hh+40): gd.line((0,i,w,i),fill=(10,12,28,int(228*min(1,i/70))))
        gm=Image.new('L',(w,hh+40),0); ImageDraw.Draw(gm).rounded_rectangle((3,-40,w-4,hh+36),r-2,fill=255); a=ImageChops.multiply(g.split()[3],gm); o.paste(Image.new('RGB',(w,hh+40),(10,12,28)),(x,y+h-hh-40),a); d.text((x+22,y+h-hh+2),tit,font=mo(30,800),fill=OR)
        if txt: d.multiline_text((x+22,y+h-hh+42),txt,font=mo(22,500),fill=TX,spacing=5)
def lamina():
    W=2400; M=48; S=24; o=Image.new('RGB',(W,6400),FO); d=ImageDraw.Draw(o); y=M; titulo(o,(W//2,y+66),'LOBO FEROZ',F(C9,126),g=7,sombra=10); d.text((W//2,y+162),'Minijefe de la montaña · nivel 19 · todo lo que lleva puesto se lo ganó en los cuentos',font=mo(34,600),fill=TX,anchor='mm'); y+=216
    w3=(W-2*M-2*S)//3; h3=900
    for i,(n,t,x) in enumerate((('quieto','Con la capucha puesta','Anda disfrazado y es de lo más educado: saluda y toca la\npuerta antes de entrar. Se la hizo a su medida, con hoyos\npara las orejas.'),('guardia','En guardia','Se agacha, muestra los dientes y arrastra el hacha\ndel leñador. Le limó el filo en dientes.'),('aullido','Con la capucha atrás','Se acabó el cuento: se le eriza la melena, aúlla a la\nluna y llega la manada.'))): caja(o,Image.open(D+n+'.png'),M+i*(w3+S),y,w3,h3,t,x,alto=142 if x.count('\n')==2 else 112)
    y+=h3+S; w4=(W-2*M-3*S)//4
    for i,(n,t,x) in enumerate((('cara','La cara','Una oreja mordida, el tajo del leñador\nen un ojo y una sonrisa que no conviene.'),('ventana','La casa de ladrillos','Hombrera derecha. Chimenea, tejas con\nnieve y una ventana con alguien adentro.'),('paja','La casa de paja','Hombrera izquierda. La veleta gira con\nel viento, y como loca cuando él sopla.'),('puerta','La casa de palos','En el antebrazo, con la puerta de escudo:\ntodavía sirve la aldaba.'),('hacha','El hacha','Un corazón calado y una rama que aún\nda hojas. Atrás, un ablandador de carne.'),('panza','La panza','La costura de los siete cabritos, con las\npiedras adentro. Las guarda para tirarlas.'),('zarpa','La zarpa enharinada','Así engañó a los cabritos: blanca,\nparecía la de la mamá.'),('capa','La capa','La luna bordada, pinos en el ruedo,\nremiendos y un tajo para la cola.'))): caja(o,Image.open(D+n+'.png'),M+(i%4)*(w4+S),y+(i//4)*(w4+S),w4,w4,t,x,alto=112)
    y+=2*(w4+S); h=590
    for i,(n,t,x) in enumerate((('oveja','El disfraz de oveja','Lo lleva amarrado a la cintura y se lo pone para emboscar.\nÉl está convencido de que es perfecto.'),('abuela','Las cosas de la abuela','El gorro de dormir y los lentes. Los usa para la siesta\ny para leer (siempre el mismo cuento: el suyo).'),('cena','Para después','Todos los días le toca. Todos los días la mira, abre la boca…\ny la vuelve a dejar en su casa.'))): caja(o,Image.open(D+n+'.png'),M+i*(w3+S),y,w3,h,t,x,alto=112)
    y+=h+S; hh=900; caja(o,Image.open(D+'nieve.png'),M,y,W-2*M,hh,None); d=ImageDraw.Draw(o); tx=M+1330; d.text((tx,y+150),'MERIENDA',font=F(C9,78),fill=(255,240,226),stroke_width=4,stroke_fill=(20,8,22)); d.multiline_text((tx+2,y+244),'La ovejita que guardó para después, hace años.\nVive en la casa de su hombro y se cree loba:\ngorro con orejas, colmillos de papel y cola postiza.\nÉl es el lobo con piel de oveja.\nElla, la oveja con piel de lobo.',font=mo(31,650),fill=TX,spacing=9,stroke_width=3,stroke_fill=(12,14,34))
    y+=hh+S; hh=748; caja(o,Image.open(D+'escala.png'),M,y,W-2*M,hh,None); d=ImageDraw.Draw(o); d.text((M+34,y+24),'ANTES Y AHORA',font=F(C9,46),fill=(255,240,226),stroke_width=3,stroke_fill=(20,8,22))
    for f,t in ((.291,'Maine Coon'),(.492,'Lobo feroz · 3,66 m'),(.698,'El lobo alfa de hoy')): d.text((M+int((W-2*M)*f),y+hh-84),t,font=mo(27,700),fill=TX,anchor='mm',stroke_width=2,stroke_fill=(12,14,34))
    y+=hh+M; o=o.crop((0,0,W,y)); o.save('/tmp/lobo/Lobo_Feroz_2_Lamina.jpg',quality=90); print(o.size)
if 'poster' in sys.argv or len(sys.argv)==1: poster()
if 'lamina' in sys.argv or len(sys.argv)==1: lamina()
