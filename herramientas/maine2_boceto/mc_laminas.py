"""mc_laminas.py [carpeta]: las cuatro láminas del rediseño. Antes: mc_gatos.py una vez, y mc_arma.py <quien> fino && mc_posa.py <quien> para el y ella."""
import sys; from mc_ver import *; import mc_escena as ES
from PIL import ImageDraw,ImageFont
def mo(s,w): f=ImageFont.truetype(os.path.join(RAIZ, 'juego/fuentes/Montserrat.ttf'),s); f.set_variation_by_axes([w]); return f
FO,OR,TX,BO=(24,19,50),(255,214,126),(240,238,252),(198,156,92)
def ab(f): z=np.load(f); return tuple(z[k] for k in z.files)
FI=lambda q,s: ab(TMP + f'F_{q}_{s}.npz')
def marco_(d,x,y,W,H,t=None): 
    d.rounded_rectangle((x-2,y-2,x+W+1,y+H+1),12,outline=BO,width=4)
    if t: d.text((x+W//2,y+H-34),t,font=mo(36,780),fill=TX,anchor='mm',stroke_width=6,stroke_fill=(24,16,50))
fo2=lambda d: hx('5a5288')*.62*(1-np.clip(d[:,1:2]*3+.7,0,1))+hx('2f2860')*np.clip(d[:,1:2]*3+.7,0,1)
def lamina(q,sal):
    ella=q=='ella'; A=40; W=1640; g=22; w3=(W-2*g)//3; H0=1660; H1=760; H2=600; Y0=210; al=Y0+H0+g+H1+g+H2+40; o=Image.new('RGB',(W+2*A,al),FO); d=ImageDraw.Draw(o)
    d.text((o.width//2,74),'MAINE COON, '+('ELLA' if ella else 'ÉL'),font=mo(92,900),fill=OR,anchor='mm'); d.text((o.width//2,158),'Rediseño con el estilo del Angora. Guerrer'+('a' if ella else 'o')+' con todo puesto',font=mo(38,700),fill=TX,anchor='mm')
    he=FI(q,'HERO'); im=ES.escena(he,-14 if ella else -8,3.02,1.385,W,H0,cx=-.22 if ella else -.10,ss=2); o.paste(im,(A,Y0)); marco_(d,A,Y0,W,H0)
    y=Y0+H0+g; ac=FI(q,'ACCION'); na=FI(q,'NADA')
    fila=[('Por detrás',foto(he,176 if ella else 170,3.35,1.24,w3,H1,cx=.12 if ella else .06,ss=2)),('En guardia' if ella else 'El rugido',foto(ac,-36 if ella else -20,3.25 if ella else 3.75,1.22 if ella else 1.58,w3,H1,cx=-.02 if ella else -.10,ss=2)),('Sin nada puesto',foto(na,-8,3.10,1.18,w3,H1,cx=.10,ss=2))]
    for i,(t,im) in enumerate(fila): x=A+i*(w3+g); o.paste(im,(x,y)); marco_(d,x,y,w3,H1,t)
    y+=H1+g; esp=FI(q,'ESPADA'); an=.62; esp=(esp[0]@np.array([[math.cos(an),math.sin(an),0],[-math.sin(an),math.cos(an),0],[0,0,1]],np.float32),)+esp[1:]
    fila=[('La cara',foto(he,-10,1.20,1.90,w3,H2,cx=.03 if not ella else -.11,ss=2,alt=2))]
    if ella: fila.append(('Los tres rasguños',foto(he,168,1.25,.70,w3,H2,cx=.22,ss=2,alt=2)))
    else: fila.append(('El león del hombro',foto(he,-34,.86,1.36,w3,H2,cx=.40,ss=2,alt=4)))
    c=(esp[0].reshape(-1,3).min(0)+esp[0].reshape(-1,3).max(0))/2; esp=(esp[0]-c.astype(np.float32),)+esp[1:]; al_=2.02; fila.append(('El mandoble',F.foto([(F.pon(esp,-14),1)],dict(giro=0,alt=3,dist=16.,mira=(0,-.06,0),fov=math.degrees(2*math.atan(al_/32))),w3,H2,AM,ss=2,fondo=fo2,centro=(0,0,0),radio=2.0,glow=.35,satura=1.08,contraste=1.05)))
    for i,(t,im) in enumerate(fila): x=A+i*(w3+g); o.paste(im,(x,y)); marco_(d,x,y,w3,H2,t)
    o.save(sal,quality=93); print(o.size)
T=TMP+'gatos/'; alto=lambda t: float(t[0][...,1].max())
esc=lambda t,k: (t[0]*k,)+t[1:]
def escalas():
    """Él mide 2,3 bloques con las orejas y ella 2,2, igual que los de hoy."""
    global n_el,n_ella,v_el,v_ella; n_el=2.3/2.5146; n_ella=2.2/2.5337; v_el=2.3/alto(ab(T+'gato_maine_coon_sin.npz')); v_ella=2.2/alto(ab(T+'gato_maine_coon_hembra_sin.npz'))
def hoy_y_nuevo(sal):
    A=40; g=22; W=809; H=930; Y0=300; o=Image.new('RGB',(2*A+2*W+g,Y0+2*(H+g)+20),FO); d=ImageDraw.Draw(o); d.text((o.width//2,78),'MAINE COON',font=mo(96,900),fill=OR,anchor='mm')
    for i,(t,s) in enumerate((('HOY','El que está en el juego'),('REDISEÑO','Con el estilo del Angora'))): d.text((A+i*(W+g)+W//2,186),t,font=mo(62,900),fill=OR,anchor='mm'); d.text((A+i*(W+g)+W//2,248),s,font=mo(38,700),fill=TX,anchor='mm')
    fi=[('Él',esc(ab(T+'gato_maine_coon.npz'),v_el),8,.0,esc(FI('el','HERO'),n_el),-8,.0),('Ella',esc(ab(T+'gato_maine_coon_hembra.npz'),v_ella),8,.0,esc(FI('ella','HERO'),n_ella),-12,-.14)]
    for j,(t,a,ga,ca,b,gb,cb) in enumerate(fi):
        y=Y0+j*(H+g)
        for i,(m,gi,cx) in enumerate(((a,ga,ca),(b,gb,cb))): x=A+i*(W+g); o.paste(foto(m,gi,2.86,1.19,W,H,cx=cx,ss=2),(x,y)); marco_(d,x,y,W,H,t)
    o.save(sal,quality=93); print(o.size)
def familia(sal):
    E=[('Maine Coon',None,None),('Bobtail','gato_gato_rubio',(1.0975,1.036)),('Mau','gato_mau_egipcio',(1.0975,1.036)),('Gato negro','gato_gato_negro',(1.069,1.0084)),('Siamés','gato_siames',(1.011,.9545)),('Angora','gato_angora',(.9916,.9404)),('Esfinge','gato_esfinge',(1.055,.986))]
    A=40; W=2080; H=600; g=26; Y0=220; o=Image.new('RGB',(2*A+W,Y0+2*(H+g)+16),FO); d=ImageDraw.Draw(o); d.text((o.width//2,80),'EL MAINE COON NUEVO CON LOS DEMÁS',font=mo(74,900),fill=OR,anchor='mm'); d.text((o.width//2,160),'Todos a la misma escala. Sigue siendo el gato más grande.',font=mo(40,700),fill=TX,anchor='mm')
    for j,se in enumerate(('el','ella')):
        X=[]; x=0
        for n,f,k in E:
            t=esc(FI(se,'HERO'),n_el if se=='el' else n_ella) if f is None else esc(ab(T+f+('' if se=='el' else '_hembra')+'.npz'),k[j]); gi=(-8 if se=='el' else -12) if f is None else 8; t=F.pon(t,gi); an=np.quantile(t[0][...,0],(.004,.996)); X.append((n,t,an))
        tot=sum(b-a for _,_,(a,b) in X)+.10*6; x=-tot/2; L_=[]
        for n,t,(a,b) in X: L_.append((n,F.pon(t,0,1.0,(x-a,0,0)),x+(b-a)/2)); x+=b-a+.10
        al=(tot+.30)*H/W; cy=al*.5-.24; DI=26.; im=F.foto([(PISO,0)]+[(t,1) for _,t,_ in L_],dict(giro=0,alt=4,dist=DI,mira=(0,cy,0),fov=math.degrees(2*math.atan(al/2/DI))),W,H,AM,ss=2,fondo=fo,centro=(0,1,0),radio=tot/2+.6,glow=.35,satura=1.08,contraste=1.05); y=Y0+j*(H+g); o.paste(im,(A,y)); d.rounded_rectangle((A-2,y-2,A+W+1,y+H+1),12,outline=BO,width=4); px=W/((tot+.30))
        for n,_,xc in L_: d.text((A+W/2+xc*px,y+H-32),n,font=mo(32,760),fill=TX,anchor='mm',stroke_width=5,stroke_fill=(24,16,50))
    o.save(sal,quality=93); print(o.size)
if __name__=='__main__':
    S_=(sys.argv[1] if len(sys.argv)>1 else TMP).rstrip('/')+'/'; escalas(); hoy_y_nuevo(S_+'Maine_Coon_rediseno_1_Hoy_y_nuevo.jpg'); lamina('el',S_+'Maine_Coon_rediseno_2_El.jpg'); lamina('ella',S_+'Maine_Coon_rediseno_3_Ella.jpg'); familia(S_+'Maine_Coon_rediseno_4_Con_los_demas.jpg')
