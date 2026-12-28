"""prueba.py salida.jpg quien "Clip:t,t,t" ... [cam=giro,alt,dist,mx,my,mz] [bl=x:z:h,...] [bi=raton_ladron] : una fila por habilidad."""
import sys, os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from estudio import *; import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
A=sys.argv[3:]; op=dict(a.split('=',1) for a in A if '=' in a); fi=[a for a in A if '=' not in a]; q=sys.argv[2]
ca=[float(x) for x in op.get('cam','60,11,8.6,0,1.05,2.2').split(',')]; bl=[tuple(float(y) for y in x.split(':')) for x in op.get('bl','0:4.2:.9,1.5:4.9:.9,-1.5:4.7:.9').split(',')]; bi=op.get('bi','raton_ladron'); W=int(op.get('W','480')); ropa=op.get('ropa','superior')
def uno(j):
    c,t=j; a=actor(q); p=a.pose(c,t) if t<a.largo(c) else a.pose('Guardia',t-a.largo(c)); S=lanza(q,c,t,(0,0,0),0,bl); z0=0
    co=S[2].get('corre'); z0=co[2]*suave((t-co[0])/(co[1]-co[0])) if co else 0
    mo=[dict(m=bi,L=[('Guardia' if 'Guardia' in mob(bi).an else 'Idle',t+x,1)],x=(x,0,z),giro=math.degrees(math.atan2(-x,-z))) for x,z,h in bl] if bi!='no' else []
    im=cuadro(dict(quien=[dict(q=q,p=p,ropa=ropa,x=(0,0,z0))],mobs=mo,hechizos=[S],cam=dict(giro=ca[0],alt=ca[1],dist=ca[2],mira=tuple(ca[3:6]),fov=30),centro=(0,1,2),radio=5),W,W*9//16,2)[...,::-1].copy(); cv2.putText(im,f'{c} {t:.2f}',(6,16),0,.45,(255,255,255),1,cv2.LINE_AA); return im
if __name__=='__main__':
    J=[(f.split(':')[0],float(t)) for f in fi for t in f.split(':')[1].split(',')]; n=int(op.get('n',len(fi[0].split(':')[1].split(',')))); actor(q); plaza(); hech(); bi!='no' and mob(bi)
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex: I=list(ex.map(uno,J))
    I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,88])
