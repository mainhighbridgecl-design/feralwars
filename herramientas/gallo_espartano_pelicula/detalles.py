"""detalles.py [nombres] : las tomas de la lámina (Forward+). Cada una es una escena; van a /tmp/gallo/L/<nombre>.png"""
import json,sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
solo=sys.argv[1].split(',') if len(sys.argv)>1 else None; K=float(os.environ.get('K','1')); D='/tmp/gallo/L/'; G='/tmp/gallo/M/gallo_poses.glb'; P=lambda t: f'/tmp/gallo/M/Pollito_{t}.glb'
estudio=dict(cielo='2b3f66',horizonte='8a7a88',horizonte2='5a5060',suelo='2a2430',fondo='2c3550',ambiente='a9b6ef',ambiente_e=.42,tono=2,expone=1.0,glow=.5,umbral=1.05,satura=1.12,contraste=1.08,ssao_i=2.0,ssao_r=.35,piso='3a4468',sombra_lejos=18,luces=[dict(rot=[-36,-34],color='ffeacb',e=1.75,sombra=True,ancho=1.0),dict(rot=[-18,150],color='ff9d5c',e=1.3),dict(rot=[-12,70],color='7fa8ff',e=.55)])
def amb(giro): l=[dict(q) for q in estudio['luces']]; l[0]['rot']=[-32,giro-46]; l[1]['rot']=[-16,giro+160]; l[2]['rot']=[-12,giro+66]; return dict(estudio,luces=l)
S={}
def toma(n,anim,g,a,d,x,y,z,wh=(600,600),fov=28,mod=None,otros=(),t=0,luz=0,**k): S[n]=(dict(ambiente=dict(amb(g+luz),**k),tomas=[dict(giro=g,alt=a,dist=d,mira=[x,y,z],fov=fov,salida=D+n+'.png',cuadros=6)],modelos=([dict(ruta=G,anim=anim,t=t)] if anim else [])+[dict(m) for m in otros]),wh)
toma('cara','Idle',14,2,3.4,0,2.72,.1); toma('casco','Guardia',14,1,3.4,.0,2.66,.25); toma('furia','Estocada',-14,2,3.7,-.02,2.42,.72); toma('dibujo','Canto',-8,3,1.75,1.24,2.60,.02)
toma('huevo','Recluta',-34,14,1.75,-.40,1.20,.22,luz=22,ambiente_e=.85); toma('espolon','Guardia',100,5,2.5,.18,.40,.22); toma('zorro','Idle',-30,4,2.9,-.82,2.92,.30); toma('capa','Guardia',176,9,5.4,-.05,1.62,-.3)
tr=['Chispa','Nuez','Casquete','Bandera','Pulga']; toma('tropa',None,0,5,5.2,0,.46,0,(2400,640),fov=22,otros=[dict(ruta=P(t),x=(i-2)*1.18,z=0,giro=(18,10,0,-8,-20)[i],anim=('Guardia','Descanso','Firme','Saludo','Dormido')[i],t=(.2,3.3,.3,.6,1.0)[i]) for i,t in enumerate(tr)])
toma('escala','Idle',0,3,18.5,0,1.45,0,(2400,780),fov=16,otros=[dict(ruta='/tmp/gallo/R/gato_quieto.glb',x=-2.7,z=.2,giro=38),dict(ruta='/home/claude/gatos-vs-perros/arte3d/monstruos/gallo_bravo/modelo.glb',x=2.75,z=.2,giro=-22),dict(ruta=P('Chispa'),x=1.62,z=.9,giro=-12,anim='Firme',t=.3)])
def hace(n):
    J,(w,h)=S[n]; f=f'/tmp/gallo/t_{n}.json'; json.dump(J,open(f,'w')); r=subprocess.run(['/tmp/gallo/escena.sh',f,f'{int(w*K)}x{int(h*K)}','plus'],capture_output=True,text=True); print(n,'listo' in r.stdout, [q for q in r.stdout.split('\n') if 'SCRIPT' in q][:2],flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(hace,[n for n in S if solo is None or n in solo]))
