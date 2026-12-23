"""lamina.py : arma el póster y la lámina con las tomas de /tmp/gallo/L"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
D='/tmp/gallo/L/'; FU='/tmp/gallo/fuentes/'; C9=FU+'cinzel-latin-900-normal.ttf'; C7=FU+'cinzel-latin-700-normal.ttf'; CD=FU+'caesar-dressing-latin-400-normal.ttf'; MO='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def mo(t,w=600): f=ImageFont.truetype(MO,t); f.set_variation_by_axes([w]); return f
F=lambda p,t: ImageFont.truetype(p,t)
def titulo(im,xy,txt,fu,c0=(255,240,170),c1=(232,140,38),borde=(74,16,20),g=8,ancla='mm',sombra=14,esp=0):
    """Letras de oro con borde oscuro y sombra."""
    W,H=im.size; m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); d.text(xy,txt,font=fu,fill=255,anchor=ancla); b=Image.new('L',(W,H),0); ImageDraw.Draw(b).text(xy,txt,font=fu,fill=255,anchor=ancla,stroke_width=g); s=b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((20,4,10),(0,sombra//2),s.point(lambda v:int(v*.75))); im.paste(borde,(0,0),b); y0,y1=m.getbbox()[1],m.getbbox()[3]; gr=Image.new('RGB',(1,y1-y0)); 
    for i in range(y1-y0): t=i/max(1,y1-y0-1); gr.putpixel((0,i),tuple(int(a*(1-t)+q*t) for a,q in zip(c0,c1)))
    G=Image.new('RGB',(W,H)); G.paste(gr.resize((W,y1-y0)),(0,y0)); im.paste(G,(0,0),m)
def poster():
    im=Image.open(D+'estocada.png').convert('RGB'); W,H=im.size; a=np.asarray(im).astype(float); y=np.linspace(0,1,H)[:,None,None]; a*=1-.30*np.clip((.22-y)/.22,0,1)-.55*np.clip((y-.86)/.14,0,1); im=Image.fromarray(a.clip(0,255).astype('uint8')); k=W/1600
    titulo(im,(W//2,int(150*k)),'GALLO ESPARTANO',F(C9,int(148*k)),g=int(9*k),sombra=int(16*k)); titulo(im,(W//2,int(272*k)),'el General del gallinero',F(C7,int(56*k)),(255,250,226),(255,214,140),g=int(5*k),sombra=int(10*k))
    d=ImageDraw.Draw(im); d.text((W//2,H-int(70*k)),'MINIJEFE  ·  NIVEL 15  ·  DOS GATOS DE ALTO',font=mo(int(40*k),700),fill=(255,232,190),anchor='mm'); im.save('/tmp/gallo/Gallo_Espartano_1_Poster.jpg',quality=92); print(im.size)
FO,TX,OR=(28,22,34),(240,230,214),(255,205,96)
def caja(o,im,x,y,w,h,tit,txt=None,r=18,alto=0):
    q=im.convert('RGB'); e=max(w/q.width,h/q.height); q=q.resize((round(q.width*e),round(q.height*e)),Image.LANCZOS); q=q.crop(((q.width-w)//2,(q.height-h)//2,(q.width-w)//2+w,(q.height-h)//2+h)); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); o.paste(q,(x,y),m); d=ImageDraw.Draw(o); d.rounded_rectangle((x,y,x+w-1,y+h-1),r,outline=(196,142,62),width=3)
    if tit:
        hh=alto or (104 if txt else 58); g=Image.new('RGBA',(w,hh+40),(0,0,0,0)); gd=ImageDraw.Draw(g)
        for i in range(hh+40): gd.line((0,i,w,i),fill=(18,10,18,int(225*min(1,i/70))))
        gm=Image.new('L',(w,hh+40),0); ImageDraw.Draw(gm).rounded_rectangle((3,-40,w-4,hh+36),r-2,fill=255); a=ImageChops.multiply(g.split()[3],gm); o.paste(Image.new('RGB',(w,hh+40),(18,10,18)),(x,y+h-hh-40),a); d.text((x+22,y+h-hh+2),tit,font=mo(30,800),fill=OR); 
        if txt: d.multiline_text((x+22,y+h-hh+42),txt,font=mo(22,500),fill=TX,spacing=5)
def lamina():
    W=2400; M=48; S=24; o=Image.new('RGB',(W,4300),FO); d=ImageDraw.Draw(o); y=M; titulo(o,(W//2,y+62),'GALLO ESPARTANO',F(C9,112),g=6,sombra=10); d.text((W//2,y+152),'Minijefe del campo · nivel 15 · carga una lanza, un escudo y cinco pollitos que creen que son un ejército',font=mo(33,600),fill=TX,anchor='mm'); y+=206
    w3=(W-2*M-2*S)//3; h3=900
    for i,(n,t,x) in enumerate((('quieto','Tranquilo','Casco abierto: se le ve la cara. Les pasa revista a sus pollitos\n(uno siempre se queda dormido).'),('frente','En guardia','El casco se cierra de un golpe: solo quedan los ojos,\nel escudo y la punta de la lanza.'),('canto','El canto del alba','Abre las alas, y por dentro está el amanecer. La cresta se\nenciende punta por punta: cuando arde entera, sale el sol.'))): caja(o,Image.open(D+n+'.png'),M+i*(w3+S),y,w3,h3,t,x,alto=112)
    y+=h3+S; w4=(W-2*M-3*S)//4
    for i,(n,t,x) in enumerate((('cara','La cara','Cicatriz de zorro, cresta de verdad\nasomando por la ranura del casco.'),('casco','El casco','Las carrilleras giran sobre las rosetas\ny bajan sobre la cara.'),('furia','Furia','A media vida le arden los ojos\ny la golilla se abre como un sol.'),('dibujo','El secreto del escudo','Por dentro, donde solo lo ve él:\nel dibujo que le hicieron los pollitos.'),('huevo','El recluta','Todavía es un huevo, pero ya va\na la guerra. Se asoma a mirar.'),('espolon','El espolón','Navaja de acero vendada a la pata\ny anilla de la granja: la número 300.'),('zorro','El trofeo','En la lanza lleva la cola del zorro\nque se metió al gallinero.'),('capa','La capa','Greca bordada, zurcidos y un remiendo\nde mantel. La cola sale por un tajo.'))): caja(o,Image.open(D+n+'.png'),M+(i%4)*(w4+S),y+(i//4)*(w4+S),w4,w4,t,x,alto=112)
    y+=2*(w4+S); hh=560; caja(o,Image.open(D+'tropa.png'),M,y,W-2*M,hh,None); d=ImageDraw.Draw(o); T=(('Chispa','El valiente: pelea\ncon un fósforo prendido'),('Nuez','El gordito: media nuez\ny un maíz en un palito'),('Casquete','El casco le queda grande\ny no ve nada'),('Bandera','Lleva el estandarte\nque pintaron con crayón'),('Pulga','El más chiquito: se duerme\nparado, con su galleta'))
    for i,(n,x) in enumerate(T): cx=M+int((W-2*M)*(.5+(i-2)*.1625)); d.text((cx,y+hh-128),n,font=mo(34,800),fill=OR,anchor='mm',stroke_width=2,stroke_fill=(24,12,24)); d.multiline_text((cx,y+hh-70),x,font=mo(22,600),fill=TX,anchor='mm',align='center',spacing=4,stroke_width=2,stroke_fill=(24,12,24))
    d.text((M+30,y+24),'SU TROPA',font=F(C9,46),fill=OR,stroke_width=3,stroke_fill=(24,12,24)); y+=hh+S; hh=748; caja(o,Image.open(D+'escala.png'),M,y,W-2*M,hh,None); d=ImageDraw.Draw(o); d.text((M+30,y+24),'ANTES Y AHORA',font=F(C9,46),fill=OR,stroke_width=3,stroke_fill=(24,12,24))
    for f,t in ((.331,'Maine Coon'),(.494,'Gallo espartano · 3,66 m'),(.690,'El de hoy en el juego')): d.text((M+int((W-2*M)*f),y+hh-96),t,font=mo(27,700),fill=TX,anchor='mm',stroke_width=2,stroke_fill=(24,12,24))
    y+=hh+M; o=o.crop((0,0,W,y)); o.save('/tmp/gallo/Gallo_Espartano_2_Lamina.jpg',quality=90); print(o.size)
import sys
if 'poster' in sys.argv or len(sys.argv)==1: poster()
if 'lamina' in sys.argv or len(sys.argv)==1: lamina()
