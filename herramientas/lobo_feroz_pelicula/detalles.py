"""detalles.py [nombres] : las tomas de la lámina (Forward+). Cada una es una escena; van a /tmp/lobo/L/<nombre>.png"""
import json,sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
sys.argv_=sys.argv; solo=sys.argv[1].split(',') if len(sys.argv)>1 else None; K=float(os.environ.get('K','1')); D='/tmp/lobo/L/'; G='/tmp/lobo/M/lobo_poses.glb'
estudio=dict(cielo='2b3f66',horizonte='8a7a88',horizonte2='5a5060',suelo='2a2430',fondo='26325a',ambiente='a9b6ef',ambiente_e=.40,tono=2,expone=1.0,glow=.5,umbral=1.05,satura=1.14,contraste=1.08,ssao_i=2.0,ssao_r=.35,piso='38446e',sombra_lejos=18,luces=[dict(rot=[-36,-34],color='ffeacb',e=1.75,sombra=True,ancho=1.0,espec=.4),dict(rot=[-18,150],color='8fb8ff',e=1.5),dict(rot=[-12,70],color='ffa860',e=.55)])
def amb(giro): l=[dict(q) for q in estudio['luces']]; l[0]['rot']=[-32,giro-46]; l[1]['rot']=[-16,giro+160]; l[2]['rot']=[-12,giro+66]; return dict(estudio,luces=l)
S={}
def toma(n,anim,g,a,d,x,y,z,wh=(600,600),fov=28,otros=(),t=0,luz=0,**k): S[n]=(dict(ambiente=dict(amb(g+luz),**k),tomas=[dict(giro=g,alt=a,dist=d,mira=[x,y,z],fov=fov,salida=D+n+'.png',cuadros=6)],modelos=([dict(ruta=G,anim=anim,t=t)] if anim else [])+[dict(m) for m in otros]),wh)
toma('cara','Idle',-26,2,4.3,.02,2.72,.55); toma('ventana','Idle',-14,5,2.0,-.98,2.60,.32,luz=18,ambiente_e=.6); toma('hacha','Idle',-6,3,3.6,-1.50,.52,.40); toma('paja','Idle',28,8,3.4,.88,2.62,.05)
toma('puerta','Idle',84,4,2.7,1.35,1.72,.05); toma('panza','Aullido',6,3,2.7,.0,1.62,.35); toma('capa','Idle',176,8,5.6,0,1.72,-.4); toma('zarpa','Guardia',4,6,2.9,.78,1.52,1.35)
toma('oveja','Oveja',-28,5,6.9,-.05,1.14,.45,(800,620)); toma('abuela','Lentes',-18,3,4.9,-.02,2.78,.35,(800,620)); toma('cena','Merienda',-6,3,4.8,-.66,2.40,.55,(800,620))
toma('escala','Idle',0,3,18.5,0,1.45,0,(2400,780),fov=16,otros=[dict(ruta='/tmp/gallo/R/gato_quieto.glb',x=-3.3,z=.2,giro=38)]+[dict(ruta=f'/home/claude/gatos-vs-perros/arte3d/caras/gato_maine_coon/{q}.glb',x=-3.3,z=.2,giro=38) for q in ('vestida_ojos_0','vestida_boca_0')]+[dict(ruta='/home/claude/gatos-vs-perros/arte3d/monstruos/lobo_alfa/modelo.glb',x=3.2,z=.2,giro=-40,esc=float(os.environ.get('ESC_VIEJO','1')))])
def hace(n):
    J,(w,h)=S[n]; f=f'/tmp/lobo/t_{n}.json'; json.dump(J,open(f,'w')); r=subprocess.run(['/tmp/lobo/escena.sh',f,f'{int(w*K)}x{int(h*K)}','plus'],capture_output=True,text=True); print(n,'listo' in r.stdout, [q for q in r.stdout.split('\n') if 'SCRIPT' in q][:2],flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as ex: list(ex.map(hace,[n for n in S if solo is None or n in solo]))
