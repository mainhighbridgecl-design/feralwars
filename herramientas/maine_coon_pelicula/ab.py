import json
HAB='a la mitad de la velocidad'
G={'musica':'pueblo.ogg','escenas':[
 {'n':'hombro','rotulos':[[0,5.2,'La espada al hombro','ahora descansa encima, y la agarra por el mango']],'pausas':[{'t':2.9,'dura':1.5,'mal':[[294,398,72]],'bien':[[308,352,78]]}]},
 {'n':'corre','rotulos':[[0,3.6,'Corriendo','el mandoble va apoyado en el hombro, no metido adentro']]},
 {'n':'golpes','de':0,'a':.86,'rotulos':[[0,.86,'Ataque normal: primer golpe',HAB]],'pausas':[{'t':.20,'dura':1.2,'mal':[[405,455,78]],'bien':[[495,474,84]]}]},
 {'n':'golpes','de':1.88,'a':2.82,'rotulos':[[1.88,2.82,'Ataque normal: el de arriba abajo',HAB]],'pausas':[{'t':2.25,'dura':1.2,'mal':[[450,515,78]],'bien':[[528,532,84]]}]},
 {'n':'habs1','de':0,'a':4.86,'rotulos':[[0,1.26,'Golpe partidor',HAB],[1.27,2.42,'Corte del rey',HAB],[2.43,3.38,'Estocada del león',HAB],[3.39,4.16,'Golpe de pomo',HAB],[4.17,4.86,'Tajo giratorio',HAB]],
  'pausas':[{'t':.40,'dura':1.2,'mal':[[442,585,80]],'bien':[[468,573,84]]},{'t':2.60,'dura':1.2,'mal':[[335,400,76]],'bien':[[300,452,86]]},{'t':3.65,'dura':1.2,'mal':[[296,330,76]],'bien':[[382,416,86]]}]},
 {'n':'habs2','de':2.52,'a':4.66,'rotulos':[[2.5,3.63,'Salto aplastante',HAB],[3.64,4.66,'Tajo doble',HAB]],'pausas':[{'t':3.03,'dura':1.3,'mal':[[448,397,84]],'bien':[[497,472,86]]},{'t':3.86,'dura':1.2,'mal':[[419,426,78]],'bien':[[468,453,84]]}]},
 {'n':'baila','rotulos':[[0,3.6,'Cuando baila','primero clava la espada a un lado']],'pausas':[{'t':.35,'dura':1.2,'mal':[[262,462,80]],'bien':[[181,358,84]]}]}]}
json.dump(G,open('/tmp/peli/ab.json','w'))
