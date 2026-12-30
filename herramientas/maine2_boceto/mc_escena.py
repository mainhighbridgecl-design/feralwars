"""El rincón del póster: un claro en el bosque de arces, al anochecer, con las hojas cayendo."""
import sys, os, math, random; from mc_ver import *
import maine2_ropa as Q
from prismas import *
OT=[tuple(rgb(x) for x in c) for c in (('#5c0f18','#94191e','#c9301f','#ef6a24','#ffb347'),('#6b1a12','#b13418','#e66a22','#fb9c35','#ffd27a'),('#4d0d1c','#7d1526','#a92330','#d5483a','#f58a4e'))]
def _t(m):
    return tris(m,{''})
def bosque(sem=3):
    fc=TMP + f'bosque{sem}.npz'
    if os.path.exists(fc): z=np.load(fc); return tuple(z[k] for k in z.files)
    az=random.Random(sem); m=Modelo('Bosque',5); m.material('Flor',(.56,.56,.56)); m.material('Metal',(.58,.58,.58)); m.material('Suelo',(1,1,1)); m.material('Tronco',(.6,.6,.6)); m.material('Copa',(.6,.6,.6)); m.pieza('Bosque',(0,0,0)) if 'Bosque' not in m.piezas else None
    # el piso: anillos disparejos de tierra oscura
    R=[0,1.2,2.2,3.4,5,7.5,11,17,28,60]; n=40
    def P(i,j): a=2*math.pi*(j%n)/n; q=random.Random(i*97+(j%n)); r=R[i]*(1+(.10*(q.random()-.5) if 0<i<9 else 0)); return V(math.cos(a)*r,(.0 if i<3 else .10*(q.random()-.4)*min(1,(R[i]-2)/6)),math.sin(a)*r)
    g0,g1,g2=hx('33264f'),hx('4a3a74'),hx('7a5f9c')
    for i in range(9):
        for j in range(n):
            q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]; k=random.Random(i*31+j).random(); co=mz(mz(g0,g1,k*.8),g2,min(1,max(0,(R[i]-3)/22)))
            for t in ((q[0],q[2],q[1]),(q[0],q[3],q[2])):
                t=np.array(t)
                if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-9: m.cara(t,V(0,1,0),co,'Suelo')
    # hojas en el suelo
    for i in range(330):
        a=az.uniform(0,2*math.pi); r=.55+az.random()**.62*(6.2 if i<250 else 13); x,z=math.cos(a)*r,math.sin(a)*r
        if z>3.2: continue
        n_=uni(V(az.uniform(-.35,.35),1,az.uniform(-.35,.35))); b=az.uniform(0,2*math.pi); Q.arce(m,V(x,.020+.03*az.random()+(.05 if r>3.4 else 0),z),V(math.cos(b),0,math.sin(b)),n_,az.uniform(.15,.26),OT[i%3],forma=Q.ARCE if i%3 else Q.ARCE3,alto=.10,comba=az.uniform(-.2,.5),g=.004)
    # hojas que caen
    for i in range(46):
        x,y,z=az.uniform(-3.4,3.4),az.uniform(.4,4.4),az.uniform(-3.5,1.3)
        if abs(x)<1.25 and y<2.75 and z>-.9: x=(1.3+az.random()*1.6)*(1 if x>0 else -1)
        n_=uni(V(az.uniform(-1,1),az.uniform(-.4,1),az.uniform(.2,1.2))); Q.arce(m,V(x,y,z),uni(V(az.uniform(-1,1),az.uniform(-1,1),az.uniform(-.4,.4))),n_,az.uniform(.13,.24),OT[i%3],forma=Q.ARCE,alto=.10,comba=az.uniform(0,.6),g=.004)
    # los arces
    tr=(hx('2a1a30'),hx('4a3046')); 
    for i,(x,z,h,s) in enumerate(((-3.0,-8,6.4,1.0),(3.3,-9.5,6.8,1.05),(-5.6,-13,7.6,1.25),(5.9,-15,8.0,1.3),(-3.9,-19,8.2,1.3),(4.4,-22,9.0,1.4),(-8.5,-17,8.4,1.4),(9.0,-18,8.8,1.45),(-7.6,-27,9.8,1.7),(8.2,-29,10,1.7))):
        L=[V(x+.22*math.sin(k*1.7+i)*s*.6,h*.62*k/7,z) for k in range(8)]; m.loft([ovalo(p,X_:=V(1,0,0),V(0,0,1),(.34-.024*k)*s*(1.5 if k==0 else 1),(.34-.024*k)*s*(1.5 if k==0 else 1),n=9,p=2.1,fase=.3) for k,p in enumerate(L)],lambda u,k,c,n:mz(tr[0],tr[1],min(1,max(0,.35+.5*n[0]+.3*n[2]))),'Tronco',jit=.08)
        for w in range(5): a=2*math.pi*w/5+i; b0=L[4+w%3]; b1=b0+V(math.cos(a)*1.3*s,.9*s,math.sin(a)*.8*s); m.tubo([b0,(b0+b1)/2+V(0,.12,0),b1],[.11*s,.08*s,.04*s],tr[0],'Tronco',n=6,jit=.05)
        c1=OT[i%3]
        for w in range(17):
            a=az.uniform(0,2*math.pi); r=az.uniform(.1,1.65)*s; y=h*.62+az.uniform(-.9,1.9)*s; p=V(x+math.cos(a)*r,y,z+math.sin(a)*r*.8); q=az.uniform(.55,.95)*s; co=(c1[1],c1[2] if w%3 else c1[3]); m.loft([ovalo(p+V(0,q*math.sin(e),0),V(1,0,0),V(0,0,1),q*math.cos(e)+.01,q*math.cos(e)+.01,n=9,p=2,fase=w) for e in np.linspace(-1.5,1.5,7)],lambda u,k,c,n,co=co:mz(co[0],co[1],min(1,max(0,.30+.55*n[1]+.25*n[0]))),'Copa',jit=.10)
    t=_t(m); np.savez(fc,*t); return t
AMB=dict(luces=[L(-36,42,'fff0da',2.05,True,espec=.4,deja=.10),L(152,30,'ffb56a',1.75,solo=True,espec=.5),L(64,14,'c9c2ff',.90,solo=True)],cielo='c9c6f4',cielo_e=.60,suelo='8a6fa8',suelo_e=.46,borde='ffe0c0',borde_e=.26,refleja='f2ecff',refleja_e=1.0)
def cielo(luna=(0.0,.018),rad=.066):
    """Anochecer con una luna grande detrás"""
    a,b,c,e=hx('191338'),hx('3b2d72'),hx('8a5aa4'),hx('f0a08a')
    def f(d):
        y=np.arcsin(np.clip(d[:,1],-1,1))[:,None]; x=np.arctan2(d[:,0],-d[:,2])[:,None]; k=np.clip((y+.02)/.17,0,1); co=np.where(k<.35,e*(1-k/.35)+c*(k/.35),np.where(k<.7,c*(1-(k-.35)/.35)+b*((k-.35)/.35),b*(1-(k-.7)/.3)+a*((k-.7)/.3))); r=np.hypot(x-luna[0],y-luna[1]); lu=np.clip((rad-r)/.0012,0,1); ha=np.exp(-np.maximum(0,r-rad)/.035)*.42; co=co*(1-ha)+hx('ffd9a0')*ha; return co*(1-lu)+(hx('ffe2b0')*(1-.16*np.clip(r/rad,0,1)))*lu
    return f
def escena(t,giro,alto,cy,W,Hh,cx=0,alt=1.3,ss=2,esc=1.0,sem=4,luna=(0,.022),rad=.058):
    DI=16.; fov=math.degrees(2*math.atan(alto/2/DI)); return F.foto([(bosque(sem),0),(F.pon(t,giro,esc,(-cx,0,0)),1)],dict(giro=0,alt=alt,dist=DI,mira=(0,cy,0),fov=fov),W,Hh,AMB,ss=ss,fondo=cielo(luna,rad),centro=(0,1,-.5),radio=3.6,glow=.45,satura=1.10,contraste=1.06,abre=5.0,niebla=('a873a8',19.0,16.0,.92))
