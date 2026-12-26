import sys, time
from ocho_vida import *
from vista import *
# uso: ver_vida.py salida.jpg "Clip@t/t/t,Clip2" cuadros giro dist z ancho alto
t=time.time(); m=todo(); sin=[n for n in m.orden if n not in m.fx]; O_=Ocho(m); v=Vista(m,[malla(m,sin),malla(m,m.fx)]); A=sys.argv; k=int(A[3]) if len(A)>3 else 8; g=float(A[4]) if len(A)>4 else -35; d=float(A[5]) if len(A)>5 else 7.0; z=float(A[6]) if len(A)>6 else .2; w=int(A[7]) if len(A)>7 else 236; h=int(A[8]) if len(A)>8 else 250
N=[(q.split('@')[0],[float(x) for x in q.split('@')[1].split('/')] if '@' in q else None) for q in A[2].split(',')]; R=hornea(m,O_,[n for n,_ in N]); print(round(time.time()-t,1)); L=[]
for n,ts in N: T,o=R[n]; ts=ts or [T*i/(k if n.endswith('_loop') else k-1) for i in range(k)]; L.append((n[:12],(lambda t,o=o,T=T: o[min(len(o)-1,int(round(t/T*(len(o)-1))))]),ts))
hoja(v,L,A[1],cols=k,w=w,h=h,giro=g,dist=d,mira=(0,1.05,z),fov=26); print(round(time.time()-t,1))
