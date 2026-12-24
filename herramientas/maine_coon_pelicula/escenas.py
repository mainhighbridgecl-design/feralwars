# Escribe los guiones de la película en /tmp/peli/e
import json
def g(nombre, **k): json.dump(dict(nombre=nombre, **k), open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
g('titulo', lugar=[214,522], hora=.15, ropa='S', dura=4.6, mira=180, espera=2.0, cosas=[[0,'cine',20,15,4.6,1.0,40,0],[.03,'cine',206,4,3.15,1.12,40,3.9],[2.9,'emo','Orgullo']])
g('antes', lugar=[543,275], hora=.33, ropa='S', dura=4.6, mira=60, espera=1.0, sigue=14, cosas=[[0,'amigo','Antes','gato_maine_coon','macho','S',.95,-1.65,60,True],[0,'cine',130,7,5.0,.95,40,0],[.02,'foco','Antes',.5],[.03,'ve',60],[.03,'amigo_ve','Antes',60,3.0],[.05,'cine',95,9,4.8,.95,40,2.2],
  [2.2,'ve'],[2.2,'amigo_ve','Antes'],[2.5,'pega'],[2.5,'amigo_pega','Antes'],[3.3,'pega'],[3.3,'amigo_pega','Antes'],[2.4,'cine',80,8,4.4,.95,40,2.0]])
g('corre', lugar=[543,275], hora=.33, ropa='S', dura=5.4, mira=180, cosas=[[0,'cine',25,8,4.0,1.0,42,0],[0,'ve',150],[.1,'cine',70,10,4.4,1.0,42,2.6],[1.2,'salta'],[2.2,'ve',60],[2.6,'cine',28,7,3.4,1.0,42,2.2],[3.8,'ve']])
barra=['corte_del_rey','torbellino_de_acero','rugido','salto_aplastante']
g('pelea', lugar=[543,275], hora=.33, ropa='S', dura=7.6, mira=60, nivel=16, hud=True, incl=-12, dist=3.7, cam=-26, barra=barra, semilla=3, espera=5.0, esconde=['PanelChat','Bendiciones','Caja','Aventura','Nombre','Clase'],
  cosas=[[0,'juego'],[0,'bicho','r1','raton_ladron',3.2,.5,{'vida':1.6}],[0,'bicho','e','erizo',4.4,2.6,{'vida':.55}],[0,'bicho','r2','raton_ladron',5.0,.4,{'vida':1.6}],
  [.35,'caza',True],[2.5,'caza',False],[2.5,'encara'],[2.53,'hab','torbellino_de_acero'],[1.0,'giracam',52,5.0],[4.5,'caza',True],[5.3,'caza',False],[5.3,'encara'],[5.33,'hab','corte_del_rey'],[6.4,'caza',True]])
# lo que siente, en la plaza de Miraluna
P=dict(lugar=[214,522], hora=.15, ropa='S', mira=180)
def cam(t, a, b=None, d=0): return [[t,'cine',*a,0]] + ([[t+.03,'cine',*b,d]] if b else [])
E=[]; t=.0
E+=[[0,'quieto',5.0]]+cam(0,[212,5,3.0,1.15,38],[206,4,2.6,1.2,38],1.8)+[[.45,'duele',.05]]                                    # 0.0 sorpresa
E+=[[2.1,'calma'],[2.1,'vida',1.0]]+cam(2.1,[196,5,3.1,1.1,38],[190,4,2.8,1.12,38],2.3)+[[2.2,'emo','Enojo']]                       # 2.1 enojo
E+=cam(4.5,[222,6,3.2,1.12,38],[214,5,2.7,1.18,38],2.2)+[[4.55,'emo','Risa']]                                                     # 4.5 risa
E+=cam(7.0,[204,2,3.5,1.05,38],[200,3,3.1,1.08,38],2.6)+[[7.05,'emo','Orgullo']]                                                  # 7.0 orgullo
E+=cam(9.95,[190,7,4.2,1.0,38],[216,6,3.9,1.0,38],3.0)+[[10.0,'emo','Baile']]                                                     # 9.95 baile
E+=[[12.9,'calma']]+cam(12.9,[204,5,3.9,1.15,38],[198,4,3.5,1.15,38],2.6)+[[13.0,'nivel']]                                         # 12.9 sube de nivel
g('emo1', dura=15.7, espera=2.0, cosas=E, semilla=2, **P)
E=[]
E+=cam(0,[214,12,3.9,.85,38],[208,9,3.6,.9,38],2.2)+[[.1,'ko'],[2.0,'levanta']]+cam(3.05,[204,4,2.9,1.1,38],[200,3,2.5,1.15,38],3.0)    # cae, se levanta y queda triste
E+=[[6.6,'calma'],[6.6,'vida',.16]]+cam(6.6,[216,5,3.1,1.0,38],[210,5,2.9,1.0,38],1.7)                                                # herido
E+=[[8.4,'vida',1.0]]+cam(8.4,[204,6,3.3,1.1,38],[198,6,3.1,1.12,38],1.7)+[[8.45,'estado','aturdido',1.6]]                             # mareado
g('emo2', dura=10.2, espera=2.0, cosas=E, semilla=2, **P)
E=[[0,'amigo','Luna','gato_maine_coon','macho','E',-.2,5.4,180]]+cam(0,[62,7,4.9,1.0,40],[74,6,4.3,1.02,40],3.6)+[[.02,'foco','Luna',.5],[.05,'amigo_ve','Luna',180,2.6],[1.42,'amigo_ve','Luna'],[1.43,'amigo_mira','Luna',174]]
E+=cam(4.3,[80,6,3.9,1.08,38],[86,5,3.5,1.1,38],3.2)+[[4.35,'emo','Carino'],[4.75,'amigo_emo','Luna','Carino']]
g('emo3', dura=7.6, espera=2.0, cosas=E, semilla=2, **{**P,'mira':0})
E=cam(0,[208,4,2.9,1.1,38],[202,4,2.6,1.15,38],3.0)+[[.02,'emo','Se_lame']]+cam(3.2,[226,5,2.9,1.1,38],[219,5,2.6,1.15,38],2.6)+[[3.22,'emo','Se_peina']]
E+=cam(5.9,[202,8,3.7,.85,38],[212,9,3.3,.8,38],4.6)+[[5.92,'emo','Ovillo']]+cam(10.7,[150,5,3.7,1.0,40],[160,5,3.4,1.0,40],2.6)+[[10.72,'emo','Se_estira']]
g('ocio1', dura=13.5, espera=2.0, cosas=E, semilla=2, **P)
E=cam(0,[210,6,3.5,.88,38],[206,6,3.2,.80,38],2.2)+[[.05,'quieto',34.5]]+cam(2.4,[204,7,3.3,.78,38],[214,8,2.9,.74,38],3.9)+[[2.4,'quieto',91.0]]
g('ocio2', dura=6.6, espera=2.0, cosas=E, semilla=2, **{**P,'hora':.455,'nubes':.12})
# lo que lleva puesto y la montura
E=[[0,'ropa','N']]+cam(0,[140,7,4.0,1.0,40],[216,6,3.7,1.0,40],5.6)+[[1.4,'ropa','S'],[2.8,'ropa','E'],[4.2,'ropa','L']]
g('ropa', dura=6.0, espera=2.0, cosas=E, semilla=2, **{**P,'ropa':'N'})
g('monta', lugar=[543,275], hora=.33, ropa='E', dura=3.6, mira=150, semilla=2, espera=1.0, antes=[[0,'monta','lobo']], cosas=cam(0,[215,7,5.2,1.3,42],[120,9,4.8,1.3,42],3.4)+[[0,'ve',150]])
# las quince habilidades, en tres lugares
def sesion(nombre, L, bichos, **k):
    cosas=[[0,'bicho',b[0],b[1],*b[2:5],{'vida':30}] for b in bichos]; t=.25
    for hab, dur, cam, pone in L:
        cosas += [[t,'calma'],[t,'lleva',0,0]] + [[t+.001*i,'trae',p[0],p[1],p[2]] for i,p in enumerate(pone)] + [[t+.01,'mira',k['mira']],[t+.02,'cineR',*cam[0],0],[t+.05,'cineR',*cam[1],dur*.9],[t+.18,'hab',hab]]; t+=dur
    g(nombre, dura=round(t+.05,2), cosas=cosas, **k); return t
atras=lambda g1,g2,d=5.0,a=17,f=46: ([180+g1,a,d,.95,f],[180+g2,a-3,d-.5,.95,f])
frente=lambda g1,g2,d=4.4,a=8,f=44: ([g1,a,d,1.05,f],[g2,a,d-.5,1.05,f])
A=[('tajo_giratorio',1.45,atras(-35,-15),[('a',1.7,-35),('b',1.6,40),('c',2.2,5)]),('embestida',1.45,atras(-50,-70,5.6,14),[('a',3.6,0),('b',2.6,45),('c',3.0,-50)]),('estocada_del_leon',1.45,([95,9,4.8,1.0,44],[80,9,4.4,1.0,44]),[('a',2.3,0),('b',3.4,60),('c',3.4,-60)]),
   ('golpe_partidor',1.6,atras(40,25),[('a',2.0,0),('b',2.4,35),('c',2.4,-35)]),('corte_del_rey',1.7,atras(-20,10),[('a',1.9,0),('b',2.1,42),('c',2.1,-42)])]
sesion('hab_mandoble', A, [('a','erizo',3,1),('b','raton_ladron',4,2),('c','raton_ladron',2,3)], lugar=[549,281], hora=.33, ropa='S', mira=60, semilla=4)
lado=lambda g1,g2,d=5.0,a=11,f=44,y=1.05: ([g1,a,d,y,f],[g2,a-2,d-.5,y,f])
B=[('grito_de_guerra',1.55,lado(62,48),[('a',2.6,14),('b',2.8,-24)]),('muro_de_acero',1.75,lado(-66,-50,5.2),[('a',2.5,16),('b',2.7,-20)]),('golpe_de_pomo',1.4,([100,9,4.2,1.0,44],[84,9,3.9,1.0,44]),[('a',1.6,0),('b',4.6,-30)]),
   ('segundo_aliento',1.75,frente(20,5,3.7),[('a',6.5,150),('b',6.5,-150)]),('fortaleza',1.75,lado(64,46,5.2),[('a',2.5,16),('b',2.7,-22)])]
sesion('hab_defensa', B, [('a','mapache',3,1),('b','erizo',4,2)], lugar=[1511,671], hora=.33, ropa='E', mira=60, semilla=5, nubes=.5)
C=[('rugido',1.8,([38,5,6.6,1.75,44],[26,3,6.0,1.75,44]),[('a',3.6,62),('b',4.0,-58)]),('salto_aplastante',1.6,atras(45,25,6.2,18),[('a',2.4,0),('b',2.8,-40)]),('tajo_doble',1.35,([100,9,4.7,1.0,44],[82,9,4.3,1.0,44]),[('a',1.9,0),('b',3.4,-60)]),
   ('torbellino_de_acero',2.3,atras(-30,20,5.6,17),[('a',2.0,25),('b',2.0,-60)]),('furia_del_bosque',2.5,frente(28,2,4.6),[('a',6.0,120),('b',6.0,-120)])]
t=sesion('hab_furia', C, [('a','oso_nieves',3,1),('b','cabra_montes',4,2)], lugar=[543,275], hora=.455, ropa='L', mira=60, semilla=6, nubes=.3)
d=json.load(open('/tmp/peli/e/hab_furia.json')); d['cosas']+=[[t,'saca','b'],[t,'trae','a',2.3,0],[t,'encara','a'],[t+.02,'cineR',128,11,5.0,.98,46,0],[t+.05,'cineR',100,9,4.5,1.0,46,3.0],[t+.1,'caza',True]]; d['dura']=round(t+3.1,2); json.dump(d,open('/tmp/peli/e/hab_furia.json','w'))
