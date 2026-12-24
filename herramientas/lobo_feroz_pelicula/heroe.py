"""heroe.py salida WxH variante [compat] : tomas de póster en el bosque nevado (Forward+ o Compatibility)"""
import json,sys,subprocess,os
sal,wh,var=sys.argv[1:4]; modo=sys.argv[4] if len(sys.argv)>4 else 'plus'
amb=dict(cielo='060c22',horizonte='2f4f92',horizonte2='22386a',suelo='121a30',curva=.20,ambiente='6f8fe6',ambiente_e=.24,tono=2,expone=1.0,glow=.6,bloom=.02,umbral=1.0,satura=1.18,contraste=1.12,ssao_i=2.2,ssao_r=.5,sin_piso=True,sombra_lejos=40,sol_ancho=22)
FAR=[-3.44,2.54,.31]
def luces(luna,frente,fr=1.0,far=2.6,lm=1.35):
    import math
    P=lambda g,h,d: [d*math.sin(math.radians(g)),h,d*math.cos(math.radians(g))]
    return [dict(rot=[-27,luna],color='9dbdff',e=lm,sombra=True,ancho=.6),
            dict(foco=P(frente,7.0,9.5),a=[0,1.9,0],color='fff2e2',e=fr*15,angulo=20,alcance=30,sombra=True,solo=2,espec=.25),     # la principal: solo al lobo
            dict(foco=P(frente+95,2.4,8.0),a=[0,1.9,0],color='ffa860',e=fr*5,angulo=26,alcance=26,solo=2,espec=.3),
            dict(foco=P(luna+34,6.0,8.0),a=[0,2.0,0],color='86b2ff',e=34,angulo=26,alcance=26,solo=2,espec=.5,sombra=True),                  # contraluz de luna, a los dos lados
            dict(foco=P(luna-34,6.0,8.0),a=[0,2.0,0],color='86b2ff',e=34,angulo=26,alcance=26,solo=2,espec=.5,sombra=True),dict(en=FAR,color='ff9a42',e=far,alcance=8.0)]
CASAS=[('paja',-7.4,-7.6,22),('palos',7.2,-6.4,-24),('ladrillos',2.0,-14.6,-4)]
def luna(g,alt,d=60,sube=0): import math; a=math.radians(g+180); return dict(Luna=[d*math.sin(a),alt,d*math.cos(a),0])
C1=[('paja',-6.2,-9.4,24),('palos',7.6,-7.4,-24),('ladrillos',2.6,-13.6,-8)]
V=dict(
 poster=dict(anim='Poster',mueve=dict(Luna=[-11.0,14.5,-70,0]),toma=dict(giro=9,alt=-4.0,dist=10.0,mira=[-.24,2.40,.2],fov=33.5),l=luces(166,-32,1.0),casas=C1),
 quieto=dict(anim='Idle',mueve=luna(9,22.5),toma=dict(giro=14,alt=1,dist=12.4,mira=[-.15,1.86,0],fov=26),l=luces(166,-26,1.0),casas=C1),
 guardia=dict(anim='Guardia',mueve=luna(-27,21.5),toma=dict(giro=-30,alt=1,dist=12.4,mira=[-.20,1.72,0],fov=26),l=luces(120,-66,1.0),casas=[('paja',4.4,-11.4,-24),('palos',9.8,-6.4,-50)]),
 aullido=dict(anim='Aullido',gira=-34,mueve=luna(4.5,14.5),toma=dict(giro=6,alt=-3,dist=12.4,mira=[-.30,2.08,0],fov=26),l=luces(172,-34,.95),casas=[('paja',-6.4,-10.4,24),('ladrillos',4.6,-13.6,-14)]),
 nieve=dict(anim='Nieve',mas=[dict(foco=[-1.6,2.6,6.4],a=[.03,.25,2.3],color='fff4e6',e=9,angulo=11,alcance=12,solo=2,espec=.2)],mueve=luna(4,24),toma=dict(giro=5,alt=2.5,dist=8.2,mira=[1.50,1.40,1.2],fov=26),l=luces(166,-28,1.0),casas=C1),
)[var]
json.dump(dict(ambiente=dict(amb,luces=V['l']+V.get('mas',[])),tomas=[dict(V['toma'],salida=sal,cuadros=8 if modo=='plus' else 4)],modelos=[dict(ruta='/tmp/lobo/M/Bosque.glb',mueve=V.get('mueve',{})),dict(ruta='/tmp/lobo/M/Copos.glb')]+[dict(ruta=f'/tmp/lobo/M/Casa_{n}.glb',x=x,z=z,giro=g,anim='Tiembla',t=0,y=V.get('y',.05)) for n,x,z,g in V.get('casas',CASAS)]+[dict(ruta=os.environ.get('GLB','/tmp/lobo/M/lobo_poses.glb'),anim=V['anim'],t=0,capa=2,giro=V.get('gira',0))]),open(f'/tmp/lobo/h_{var}.json','w'))
print(subprocess.run(['/tmp/lobo/escena.sh',f'/tmp/lobo/h_{var}.json',wh,modo],capture_output=True,text=True).stdout[-60:])
