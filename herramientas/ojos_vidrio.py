"""ojos_vidrio.py: los ojos de vidrio de los gatos. Lisos y brillantes, con el color en cada vértice (un degradado sin cortes), y asentados en el pelaje: el borde sigue la piel de la
cabeza y el centro sobresale como una cuenta. Lo que distingue a uno de otro es la silueta (forma), no un dibujo adentro.

Todo va en grados vistos desde el centro del ojo: x hacia la oreja, y hacia arriba. Cuelga de los huesos de siempre: Cabeza (el ojo), Pupila (mira), PupilaG (crece) y Parpado.
  forma   los puntos del contorno; con un 1 al final, ese punto es una esquina · cen el centro · sube cuánto más arriba va todo · k el tamaño (él, ella) · alto y base: el radio del centro y del borde
Lo que el juego hace distinto con estos (personaje_vivo.gd): el párpado abierto va encogido (METE) bajo la piel y sale entre los ASOMA grados; gira CIERRA veces lo que dice la animación;
la pupila se mueve MIRA veces, y la grande crece desde más adentro (HUNDE).

Para sumar uno: su función, su fila en VIDRIO y nada más. Numpy."""
import math, random
import numpy as np
NEGRO = np.array((.050, .034, .044)); BLANCO = np.array((1., 1, 1)); AMBAR = ((1.0, .8745, .3843), (1.0, .7176, .1765), (.9843, .549, .1098))
METE, ASOMA, CIERRA, MIRA, HUNDE = .66, (15, 24), 1.35, .3, .845

def spline(P,n=48,k=.5):
    """curva cerrada que pasa por los puntos; un punto con tercer valor 1 es una esquina"""
    P=[(*p,0)[:3] for p in P]; N=len(P); o=[]
    for i in range(N):
        p0,p1,p2,p3=(np.array(P[(i+q)%N][:2],float) for q in (-1,0,1,2)); c1,c2=P[i][2],P[(i+1)%N][2]
        m1=(p2-p0)*k if not c1 else (p2-p1)*.6; m2=(p3-p1)*k if not c2 else (p2-p1)*.6
        for t in np.linspace(0,1,max(2,n//N),endpoint=False): h=(2*t**3-3*t*t+1,t**3-2*t*t+t,-2*t**3+3*t*t,t**3-t*t); o.append(h[0]*p1+h[1]*m1+h[2]*p2+h[3]*m2)
    return np.array(o)
class Ojo:
    def __init__(g,sg,c,n,s,u,R,e,tonos,piel,q,ella=False):
        g.ella=ella; q=dict(q); k=q.get('k',(1.05,1.0))[int(ella)]; q['sube']=q.get('sube',0)+(0 if ella else 1.5); q['forma']=[(p[0]*k,p[1]*k+q.get('sube',0),*p[2:]) for p in q['forma']]; q['cen']=(q['cen'][0]*k,q['cen'][1]*k+q.get('sube',0)); g.k=k; g.y0=q.get('sube',0)
        g.sg,g.c,g.n,g.s,g.u,g.R,g.e,g.tonos,g.piel,g.q=sg,np.array(c,float),np.array(n,float),np.array(s,float),np.array(u,float),R*e,e,[np.array(t,float) for t in tonos],piel,q
        g.C=spline(q['forma'],q.get('puntos',48)); g.cen=np.array(q.get('cen',g.C.mean(0)),float); g.caras=[]; g.fino=1.0; g.alto=q.get('alto',.93); g.canto=q.get('canto',.035)
    def d(g,x,y): x=math.radians(x*g.sg); y=math.radians(y); return g.n*math.cos(x)*math.cos(y)+g.s*math.sin(x)*math.cos(y)+g.u*math.sin(y)
    def rho(g,x,y):
        """0 en el centro, 1 en el borde de la forma"""
        v=np.array((x,y))-g.cen; r=np.linalg.norm(v)
        if r<1e-6: return 0.0
        a=math.atan2(v[1],v[0]); return r/float(np.interp(a,g._a,g._r,period=2*math.pi))
    def prepara(g):
        v=g.C-g.cen; a=np.arctan2(v[:,1],v[:,0]); r=np.linalg.norm(v,axis=1); i=np.argsort(a); g._a,g._r=a[i],r[i]
    def radio(g,x,y,sale=0.0):
        k=min(1.0,g.rho(x,y)); b=max(g.q.get('base',.74),g.piel(x*g.sg,y)+.012); return b+(g.alto-b)*max(0,1-k**3.2)**.70+sale
    def en(g,x,y,sale=0.0): return g.c+g.d(x,y)*g.R*g.radio(x,y,sale)
    def tono(g,t): a,b,c=g.tonos; t=np.clip(t,0,1); return a+(b-a)*t*2 if t<.5 else b+(c-b)*(t*2-1)
    def cara(g,h,P,col,a,cl=0,fila=0,som=1.0,t=0.0,liso=False): g.caras.append(dict(h=h,P=np.array(P,float),col=np.clip(np.array(col,float),0,1),a=a,cl=cl,fila=fila,som=som,t=t,liso=liso))
    def superficie(g,h,C,cen,pinta,aros=(0,.14,.28,.42,.56,.68,.79,.88,.95,1.0),sale=0.0):
        """una mancha con el color en cada vértice. pinta(x,y,rho_propio) -> (color, alfa, clase, t, som): t y som, para volver a pintarlo con otro color"""
        C=np.asarray(C); cen=np.asarray(cen,float); N=len(C); F=[]; aros=aros if g.fino>.9 or len(aros)<5 else (0,.35,.65,.86,1.0)
        for f in aros: Q=[cen+(p-cen)*f for p in C] if f>0 else [cen]*N; F.append([(g.en(*p,sale),*pinta(p[0],p[1],f)) for p in Q])
        for a,b in zip(F[:-1],F[1:]):
            for i in range(N):
                j=(i+1)%N; V=[b[i],b[j],a[j],a[i]] if a is not F[0] or aros[0]>0 else [b[i],b[j],a[i]]
                g.cara(h,[v[0] for v in V],[v[1] for v in V],V[0][2],V[0][3],t=[v[4] if len(v)>4 else 0 for v in V],som=[v[5] if len(v)>5 else 1 for v in V],liso=True)
    def ovalo(g,x,y,rx,ry,gira=0,n=20): n=max(8,round(n*g.fino)); a0=math.radians(gira); return np.array([(x+math.cos(t)*rx*math.cos(a0)-math.sin(t)*ry*math.sin(a0),y+math.cos(t)*rx*math.sin(a0)+math.sin(t)*ry*math.cos(a0)) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
    def brillo(g,x,y,rx,ry=None,gira=0,sale=.034,h='Cabeza',n=20,xm=True):
        C=g.ovalo(x*(g.sg if xm else 1),y,rx,ry or rx,gira*(g.sg if xm else 1),n); g.superficie(h,C,C.mean(0),lambda *_:(BLANCO,.50,0),aros=(0,.6,1.0),sale=sale)
    def delineado(g,ancho,sale=.012,col=None,ala=0.0):
        """la línea del ojo: ancho(o, y) en grados según hacia dónde (o: ángulo alrededor del centro)"""
        N=len(g.C); v=g.C-g.cen; nor=np.roll(g.C,-1,0)-np.roll(g.C,1,0); nor=np.stack([nor[:,1],-nor[:,0]],1); nor/=np.linalg.norm(nor,axis=1,keepdims=True); s=np.sign((nor*v).sum(1)); nor*=s[:,None]
        W=np.array([ancho(math.degrees(math.atan2(*x[::-1]))) for x in v]); col=NEGRO if col is None else col
        A=[g.en(*(g.cen+(p-g.cen)*.965),.006) for p in g.C]; B=[g.en_piel(*(p+n_*w*.55),.060) for p,n_,w in zip(g.C,nor,W)]; D=[g.en_piel(*(p+n_*w),.006) for p,n_,w in zip(g.C,nor,W)]
        for i in range(N):
            j=(i+1)%N
            if W[i]+W[j]<.15: continue
            g.cara('Cabeza',(A[i],A[j],B[j],B[i]),col*1.25,1.0); g.cara('Cabeza',(B[i],B[j],D[j],D[i]),col,1.0)
    def en_piel(g,x,y,sale=0.0): return g.c+g.d(x,y)*g.R*(max(g.q.get('base',.74)-.02,g.piel(x*g.sg,y))+sale)
    def ala(g,desde,hasta,grueso,sale=.05,n=6):
        """el rabito del delineado, hacia la oreja"""
        a,b=np.array(desde,float),np.array(hasta,float); v=b-a; m=(a+b)/2+np.array((v[1],-v[0]))*.16; T=np.linspace(0,1,n); K=[(1-t)**2*a+2*t*(1-t)*m+t*t*b for t in T]; nn=np.array((-v[1],v[0]))/np.linalg.norm(v)
        A=[g.en_piel(*(k+nn*grueso*(1-t)*.5),sale*(1-t)+.012) for k,t in zip(K,T)]; B=[g.en_piel(*(k-nn*grueso*(1-t)*.5),sale*(1-t)+.012) for k,t in zip(K,T)]
        for i in range(n-1): g.cara('Cabeza',(A[i],A[i+1],B[i+1],B[i]),NEGRO,1.0)
    def pestanas(g,A=((28,13),(50,14),(72,12)),grueso=3.4):
        if not g.ella: return
        for a,L in A:
            r=float(np.interp(math.radians(a),g._a,g._r,period=2*math.pi)); p=g.cen+np.array((math.cos(math.radians(a)),math.sin(math.radians(a))))*r; b=math.radians(a*.55+22); g.ala(p,p+np.array((math.cos(b),math.sin(b)))*L,grueso,sale=.06)
    def halo(g,ancho,cl=5,sale=.016,dientes=0.0,som=1.0):
        """pelo claro alrededor del ojo, pegado a la piel"""
        az=random.Random(5); N=len(g.C); v=g.C-g.cen; r=np.linalg.norm(v,axis=1,keepdims=True); W=np.array([ancho(math.degrees(math.atan2(*x[::-1]))) for x in v])[:,None]; I_=[g.en_piel(*p,sale+.006) for p in g.C-v/r*2]; F_=[g.en_piel(*p,sale*.2) for p in g.C+v/r*(W*(1+dientes*np.array([[az.uniform(-.5,.8)] for _ in range(N)])))]
        M_=[g.en_piel(*p,sale+.004) for p in g.C+v/r*W*.55]
        for i in range(N):
            j=(i+1)%N
            if W[i]+W[j]<.3: continue
            k=az.uniform(.93,1.04)*som; g.cara('Cabeza',(I_[i],I_[j],M_[j],M_[i]),(1,1,1),1.0,cl,som=k); k=az.uniform(.90,1.02)*som; g.cara('Cabeza',(M_[i],M_[j],F_[j],F_[i]),(1,1,1),1.0,cl,som=k)
    def parpado(g,giro=60.0):
        """el párpado: una tapa de pelo que cerrada abraza el ojo. Se dibuja cerrado y se guarda girado hacia arriba; abierto, el juego lo mete bajo la piel"""
        az=random.Random(3); xs=g.C[:,0]; a0,a1=xs.min(),xs.max(); mx=(a0+a1)/2; hw=(a1-a0)/2+2.5; K=12 if g.fino>.9 else 6; T=np.sin(np.linspace(-1,1,K+1)*math.pi/2*.92)/math.sin(math.pi/2*.92); N=len(g.C)
        def corta(x):
            q=[]
            for i in range(N):
                a,b=g.C[i],g.C[(i+1)%N]
                if (a[0]-x)*(b[0]-x)<=0 and abs(a[0]-b[0])>1e-9: q.append(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]))
            return (max(q),min(q)) if q else (0,0)
        ang=-giro*1.05; ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang)); gira=lambda p:(lambda v:g.c+v*ca+np.cross(g.s,v)*sa+g.s*(g.s@v)*(1-ca))(p-g.c); F=[]
        lim=[corta(float(np.clip(mx+t*(hw-2.5),a0+.3,a1-.3))) for t in T]
        for f_,sale in ((0,.050),(.10,.056),(.26,.056),(.44,.056),(.62,.056),(.80,.052),(1.0,.040),(1.22,.012)) if g.fino>.9 else ((0,.050),(.12,.056),(.45,.058),(.80,.054),(1.22,.012)):
            fila=[]
            for t,(ar,ab) in zip(T,lim): x=mx+t*hw; lo=ab-2.2; hi=ar+3.0; y=lo+(hi-lo)*f_; fila.append(gira(g.c+g.d(x,y)*g.R*(g.radio(min(max(x,a0+1),a1-1),min(max(y,ab),ar))+sale-.02*max(0,abs(t)-.8)/.2)))
            F.append(fila)
        for i,(a,b) in enumerate(zip(F[:-1],F[1:])):
            for j in range(K): g.cara('Parpado',(a[j],a[j+1],b[j+1],b[j]),NEGRO,1.0,0 if i==0 else 1,fila=i,som=1 if i==0 else az.uniform(.95,1.04))

# ------------------------------------------------------------------------------------------------------ cómo se pintan
mez=lambda a,b,k: a+(b-a)*np.clip(k,0,1)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def oscuro(g,hondo=.13,sube=.52,vivo=1.0):
    lo,hi=g.C[:,1].min(),g.C[:,1].max()
    def p(x,y,f): v=(y-lo)/(hi-lo); som=mez(vivo,hondo,ss(-.02,sube,v))*mez(1,.5,ss(.86,1,f)); t=mez(.1,1.0,ss(0,.45,v)); return g.tono(t)*som,.42,3,t,som
    g.superficie('Cabeza',g.C,g.cen,p)
def iris(g,arriba=.30,luz=0.0,borde=.35):
    lo,hi=g.C[:,1].min(),g.C[:,1].max()
    def p(x,y,f): v=(y-lo)/(hi-lo); som=mez(1.0,arriba,ss(.30,.95,v))*mez(1,borde,ss(.80,1,f)); t=mez(luz,1.0,ss(.05,.70,v)); return g.tono(t)*som,.42,3,t,som
    g.superficie('Cabeza',g.C,g.cen,p)
def pupila(g,x,y,rx,ry,G=1.22):
    y+=g.y0; C=g.ovalo(x*1,y,rx,ry,0,28); pt=lambda a,b,f:(NEGRO*mez(1.6,1,f),1.0,0); g.superficie('Pupila',C,C.mean(0),pt,aros=(0,.35,.7,1),sale=.018); C=g.ovalo(x,y,rx*G,ry*G,0,28); g.superficie('PupilaG',C,C.mean(0),pt,aros=(0,.35,.7,1),sale=.024)
def B(g,x,y,rx,ry=None,gira=0,h='Pupila',**k): g.brillo(x,y+g.y0,rx,ry,gira,h=h,**k)
def L_(arr,aba,a0=0,a1=50): return lambda a: mez(aba,arr,ss(a0,a1,a if a<90 else 180-a)) if a>-90 else aba

# ------------------------------------------------------------------------------------------------------ cada modelo
def almendra(g): iris(g,.20,.0,.36); pupila(g,-1,2,14.0,16.5); g.delineado(L_(3.8,1.0,-10,60)); g.ala((34*g.k,15*g.k+g.y0),(50*g.k,27*g.k+g.y0),5.4); g.pestanas(((52,12),(76,10))); B(g,-6,11,5.6,6.8,-20); B(g,7,-6,2.4)
def mimoso(g): oscuro(g,.12,.50); g.delineado(L_(2.8,.5)); g.pestanas(((24,12),(46,13))); B(g,-4,11,8.0,9.2,-15,h='Pupila'); B(g,9,-7,3.8,h='Pupila'); B(g,-13,-4,1.8,h='Pupila')
def alto(g): oscuro(g,.11,.55); g.delineado(L_(2.6,.6)); g.pestanas(((35,12),(60,12))); B(g,-3,13,6.2,9.2,-8,h='Pupila'); B(g,5,-9,3.0,3.8,h='Pupila')
def sonador(g): iris(g,.36,.0,.42); pupila(g,0,-5,13.5,17); g.delineado(L_(5.6,.8,0,30)); g.ala((30*g.k,2*g.k+g.y0),(43*g.k,8*g.k+g.y0),5.0); g.pestanas(((22,11),(45,11))); B(g,-7,0,5.4,4.8); B(g,8,-13,2.8)
VIDRIO=dict(
    almendra=dict(n='Almendra', forma=[(-34,-8,1),(-20,11),(-2,22),(18,22),(37,16,1),(29,-2),(10,-15),(-13,-17)],hace=almendra,cen=(0,2),color='Verde',sube=3),
    mimoso=dict(n='Tierno', forma=[(-28,13),(-12,28),(11,26),(26,12),(32,-5),(21,-18),(0,-23),(-21,-17),(-32,-2)],hace=mimoso,cen=(0,0),color='Ámbar',sube=4),
    alto=dict(n='Perla', forma=[(-21,2),(-15,22),(0,31),(15,22),(21,2),(15,-17),(0,-25),(-15,-17)],hace=alto,cen=(0,2),color='Turquesa',sube=5),
    sonador=dict(n='Soñador', forma=[(-31,7,1),(-12,11),(10,10),(33,3,1),(28,-11),(12,-22),(-8,-23),(-26,-12)],hace=sonador,cen=(0,-4),color='Celeste',sube=4),
)
