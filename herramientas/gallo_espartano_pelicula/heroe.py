"""heroe.py salida WxH variante  : tomas de póster en la granja (Forward+)"""
import json,sys,subprocess
sal,wh,var=sys.argv[1:4]; T=['Chispa','Nuez','Casquete','Bandera','Pulga']
amb=dict(cielo='1f4a92',horizonte='ff9a4a',horizonte2='d98a5a',suelo='3a2e2a',curva=.13,ambiente='8fa4f0',ambiente_e=.30,tono=2,expone=1.0,glow=.55,bloom=.0,umbral=1.05,satura=1.16,contraste=1.10,ssao_i=2.4,ssao_r=.5,sin_piso=True,sombra_lejos=34,sol_ancho=22)
def luces(sol,frente,fr=1.05): return [dict(rot=[-13,sol],color='ffb25e',e=2.1,sombra=True,ancho=.6,disco=1),dict(rot=[-28,frente],color='ffe0b8',e=fr,sombra=False),dict(rot=[-14,frente+100],color='6f9bff',e=.40)]
V=dict(
 frente=dict(anim='Guardia',toma=dict(giro=13,alt=.5,dist=12.4,mira=[.05,1.95,0],fov=27.5),l=luces(176,-34),P=[(-1.55,1.35,16,'Guardia',.2),(-2.35,.55,24,'Guardia',.7),(1.60,1.55,-4,'Guardia',.45),(2.35,.70,-18,'Au',.22),(.25,2.45,6,'Guardia',.9)]),
 lado=dict(anim='Guardia',toma=dict(giro=-44,alt=.5,dist=12.6,mira=[.25,1.95,.1],fov=27.5),l=luces(136,-88,1.15),P=[(-1.0,2.0,-12,'Guardia',.2),(.35,2.55,-6,'Guardia',.7),(-2.1,1.0,-25,'Guardia',.45),(-2.3,-.55,-30,'Au',.22),(1.55,2.3,-2,'Guardia',.9)]),
 canto=dict(anim='Canto',toma=dict(giro=6,alt=-1.5,dist=13.2,mira=[0,2.15,0],fov=30),l=luces(178,-30,.85),P=[(-1.35,1.6,10,'Festejo',.1),(-2.2,.9,18,'Au',.22),(1.35,1.6,-8,'Festejo',.3),(2.2,.8,-18,'Festejo',.14),(.1,2.2,2,'Saludo',.6)]),
 poster=dict(anim='Guardia',toma=dict(giro=-36,alt=-1.0,dist=13.6,mira=[.32,2.28,.1],fov=29),l=luces(150,-80,1.2),P=[(-1.15,1.9,-14,'Guardia',.2),(.15,2.5,-8,'Guardia',.7),(-2.15,.75,-22,'Guardia',.45),(2.35,1.25,-6,'Au',.22),(1.35,2.15,-4,'Guardia',.9)]),
 quieto=dict(anim='Idle',toma=dict(giro=18,alt=1,dist=12.6,mira=[.05,1.95,0],fov=28),l=luces(190,-20,1.2),P=[(-1.7,1.0,24,'Descanso',3.3),(1.75,1.2,-10,'Firme',.3),(-2.5,-.2,30,'Firme',.9),(2.55,.3,-20,'Saludo',.6),(.55,1.95,10,'Dormido',1.0)]),
 estocada=dict(anim='Estocada',mueve=dict(Letrero=[0,-9,0,0]),toma=dict(giro=-50,alt=-4.5,dist=10.6,mira=[.30,2.12,.86],fov=33),l=luces(128,-96,1.15),P=[(-.75,2.15,-6,'Estocada',.3),(-1.75,.20,-10,'Carrera',.2),(.62,3.0,0,'Guardia',.7),(-2.2,-.95,-18,'Au',.22),(-1.55,1.75,-4,'Tropiezo',.17)]))[var]
json.dump(dict(ambiente=dict(amb,luces=V['l']),tomas=[dict(V['toma'],salida=sal,cuadros=8)],modelos=[dict(ruta='/tmp/gallo/M/Granja.glb',mueve=V.get('mueve',{})),dict(ruta='/tmp/gallo/M/gallo_poses.glb',anim=V['anim'],t=0)]+[dict(ruta=f'/tmp/gallo/M/Pollito_{t}.glb',x=x,z=z,giro=g,anim=a,t=s) for t,(x,z,g,a,s) in zip(T,V['P'])]),open(f'/tmp/gallo/h_{var}.json','w'))
print(subprocess.run(['/tmp/gallo/escena.sh',f'/tmp/gallo/h_{var}.json',wh,'plus'],capture_output=True,text=True).stdout[-60:])
