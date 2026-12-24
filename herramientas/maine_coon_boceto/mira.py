"""mira.py modelo.glb salida.jpg "giro:alt:dist:x,y,z[:fov]" ... [--w=700 --h=800 --plus --cols=3] : tomas rápidas, una al lado de la otra"""
import sys, json, subprocess, cv2, numpy as np
a=[q for q in sys.argv[1:] if not q.startswith('--')]; o={q[2:].split('=')[0]:q.split('=')[1] if '=' in q else 1 for q in sys.argv[1:] if q.startswith('--')}
glb,sal,T=a[0],a[1],a[2:]; W,H=int(o.get('w',700)),int(o.get('h',800)); plus='plus' in o; tomas=[]
for i,t in enumerate(T):
    p=t.split(':'); tomas.append(dict(giro=float(p[0]),alt=float(p[1]),dist=float(p[2]),mira=[float(x) for x in p[3].split(',')],fov=float(p[4]) if len(p)>4 else 26,salida=f'/tmp/mc/_t{i}.png',cuadros=6 if plus else 3))
amb=dict(cielo='7fa6d8',horizonte='dfe6ee',suelo='5a6272',horizonte2='9aa7ba',curva=.2,ambiente='c8d6f4',ambiente_e=.42,tono=0,glow=.3,umbral=1.1,contraste=1.06,satura=1.05,piso='6d7a92',luces=[dict(rot=[-40,-34],color='fff2de',e=1.15,sombra=True),dict(rot=[-14,150],color='b8d6ff',e=.8),dict(rot=[-10,60],color='ffd9b0',e=.35)])
if plus: amb.update(tono=2,ambiente_e=.35)
json.dump(dict(ambiente=amb,tomas=tomas,modelos=[dict(ruta=glb)]),open('/tmp/mc/_m.json','w'))
r=subprocess.run(['/tmp/mc/escena.sh','/tmp/mc/_m.json',f'{W}x{H}','plus' if plus else 'compat'],capture_output=True,text=True).stdout
L=[cv2.imread(t['salida']) for t in tomas]; c=int(o.get('cols',3)); L+=[np.zeros_like(L[0])]*(-len(L)%c); cv2.imwrite(sal,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]),[cv2.IMWRITE_JPEG_QUALITY,90]); print(r.strip()[-300:],len(tomas))
