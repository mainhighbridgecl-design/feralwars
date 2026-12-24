# guiones del antes y el ahora: /tmp/peli/e/c_<escena>_<a|n>.json
import json
PR=dict(lugar=[543,275],hora=.33,ropa='S',mira=60)
E={
 'hombro': dict(PR, dura=5.2, espera=2.0, cosas=[[0,'calma'],[0,'proxima',60],[0,'cineR',200,16,2.75,1.12,40,0],[.03,'cineR',322,7,2.60,1.15,40,5.0]]),
 'corre': dict(PR, dura=3.6, espera=1.5, sigue=14, cosas=[[0,'ve',60],[0,'cineR',180,16,3.0,1.10,42,0],[.05,'cineR',205,11,2.9,1.08,42,3.5]]),
 'golpes': dict(PR, fps=60, dura=2.85, cosas=[[0,'cineR',-38,9,3.5,1.02,42,0],[.05,'pega'],[.98,'pega'],[1.91,'pega']]),
 'habs1': dict(PR, fps=60, dura=4.9, cosas=[[0,'cineR',-38,9,3.5,1.02,42,0],[.05,'gesto','golpe_partidor'],[1.28,'gesto','corte_del_rey'],[2.45,'gesto','estocada_del_leon'],[3.40,'gesto','golpe_de_pomo'],[4.18,'gesto','tajo_giratorio']]),
 'habs2': dict(PR, fps=60, dura=4.7, cosas=[[0,'cineR',-38,9,3.5,1.02,42,0],[.05,'gesto','rugido'],[1.40,'gesto','muro_de_acero'],[2.55,'gesto','salto_aplastante'],[3.65,'gesto','tajo_doble']]),
 'baila': dict(PR, dura=3.6, espera=2.0, cosas=[[0,'calma'],[0,'cineR',-22,8,3.5,1.05,40,0],[.3,'emo','Baile']]),
 'triste': dict(PR, dura=2.8, espera=2.0, cosas=[[0,'calma'],[0,'cineR',-60,7,3.5,.85,40,0],[.05,'emo','Tristeza']]),
}
for n,d in E.items():
    for v in 'an':
        q=dict(nombre=f'c_{n}_{v}',**d)
        if v=='a': q['modelo']='res://_prueba/antes/modelo.glb'
        json.dump(q,open(f'/tmp/peli/e/c_{n}_{v}.json','w'))
print(sum(d['dura']*d.get('fps',30) for d in E.values()),'cuadros por version')
