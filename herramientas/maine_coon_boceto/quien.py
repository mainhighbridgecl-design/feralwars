"""quien.py pose giro:alt:dist:x,y,z:fov WxH px,py ... : qué pieza se ve en ese píxel"""
import sys, math, numpy as np
sys.path.insert(0,'/home/claude/gatos-vs-perros/herramientas'); import maine_coon as M
pose,cam,wh=sys.argv[1:4]; g,al,di,mi,fv=(cam.split(':')+['26'])[:5]; g,al,di,fv=map(float,(g,al,di,fv)); mi=np.array([float(x) for x in mi.split(',')]); W,H=map(int,wh.split('x'))
m=M.construir(pose,0); T=[];N=[]
for n in m.orden:
    for f in m.piezas[n]['caras']:
        p=np.asarray(f[0]); 
        for a in range(1,len(p)-1): T.append((p[0],p[a],p[a+1])); N.append((n,f[2] if len(f)>2 else None,f[3] if len(f)>3 else None))
T=np.array(T); a,b=math.radians(g),math.radians(al); d=np.array([math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)]); C=mi+d*di; F=-d; R=np.cross(F,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,F); t=math.tan(math.radians(fv)/2)
for q in sys.argv[4:]:
    px,py=map(float,q.split(',')); r=F+R*((px-W/2)/(H/2))*t+U*((H/2-py)/(H/2))*t; r/=np.linalg.norm(r)
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; h=np.cross(r,e2); det=(e1*h).sum(1); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0); s=C-T[:,0]; u=(s*h).sum(1)*inv; qv=np.cross(s,e1); v=(qv@r)*inv; tt=(e2*qv).sum(1)*inv; hit=ok&(u>=0)&(v>=0)&(u+v<=1)&(tt>1e-4)&(det>0)
    i=np.where(hit)[0]; i=i[np.argsort(tt[i])][:4]; print(q,[(N[j][0],round(float(tt[j]),3),np.round(C+r*tt[j],3).tolist()) for j in i])
