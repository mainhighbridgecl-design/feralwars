"""familia.py : los cinco mobs con adjetivo juntos, a la misma escala que el gato"""
import json, sys, os, subprocess, math
R = '/home/claude/gatos-vs-perros/arte3d/pruebas/'; CA = '/home/claude/gatos-vs-perros/arte3d/caras/gato_maine_coon/'; buho = next(p for p in ('/tmp/buho/M/buho.glb', '/tmp/buho/M/buho_a.glb', R + 'buho/Buho_Hechicero.glb') if os.path.exists(p))
FOV, DIST, MX, MY, ZZ = 15.6, 24, .10, 1.80, 3.4                       # ZZ: la fila va delante del cartel
amb = dict(cielo='060c22', horizonte='2f4f92', horizonte2='22386a', suelo='121a30', curva=.20, ambiente='7d9bf0', ambiente_e=.40, tono=2, expone=1.0, glow=.5, bloom=.0, umbral=1.02, satura=1.16, contraste=1.08, ssao_i=2.0, ssao_r=.45, sin_piso=True, sombra_lejos=46,
    luces=[dict(rot=[-27, 160], color='9dbdff', e=1.0, sombra=True, ancho=.6), dict(rot=[-30, -36], color='fff2e2', e=1.45, sombra=True, solo=2, ancho=.8, espec=.3), dict(rot=[-10, 62], color='ffab66', e=.42, solo=2), dict(rot=[-26, 200], color='86b2ff', e=1.2, solo=2), dict(rot=[-26, 128], color='86b2ff', e=1.2, solo=2), dict(en=[-3.44, 2.54, .31], color='ff9a42', e=2.6, alcance=8.0)])
#    nombre, x, z, giro, modelos, animación, segundo, principal
Q = [('Ratón ladrón', -5.35, .7, 18, [R + 'raton/Raton_Ladron.glb'], 'Idle', .4, 0), ('Erizo espadachín', -3.98, .55, 15, [R + 'erizo/Erizo_Espadachin.glb'], 'Idle', .5, 0), ('Maine Coon', -2.45, .3, 18, ['/tmp/gallo/R/gato_quieto.glb', CA + 'vestida_ojos_0.glb', CA + 'vestida_boca_0.glb'], None, 0, 0),
     ('LOBO FEROZ', .15, 0, 2, ['/tmp/lobo/M/todo.glb'], 'Idle', 2.3, 1), ('Gallo espartano', 2.95, .1, -10, ['/tmp/gallo/M/gallo_poses.glb'], 'Idle', 0, 0), ('Búho hechicero', 5.25, .3, -18, [buho], 'Idle', .6, 0)]
if 'foto' in sys.argv:
    M = [dict(ruta='/tmp/lobo/M/Bosque.glb', mueve=dict(Luna=[0, -80, -62, 0], Detalle=[0, -9, 0, 0])), *[dict(ruta='/tmp/lobo/M/Casa_%s.glb' % n, x=x, z=z, giro=g, anim='Tiembla', t=0, y=.05) for n, x, z, g in (('paja', -6.4, -9.4, 24), ('palos', 7.4, -7.4, -24), ('ladrillos', 3.4, -13.6, -8))]] + [dict(ruta=r, x=x, z=z + ZZ, giro=g, capa=2, **({'anim': an, 't': t} if an else {})) for n, x, z, g, L, an, t, _ in Q for r in L]
    json.dump(dict(ambiente=amb, tomas=[dict(giro=0, alt=3.5, dist=DIST, mira=[MX, MY, ZZ], fov=FOV, salida='/tmp/lobo/L/familia.png', cuadros=6)], modelos=M), open('/tmp/lobo/t_familia.json', 'w')); print(subprocess.run(['/tmp/lobo/escena.sh', '/tmp/lobo/t_familia.json', '2400x1130', 'plus'], capture_output=True, text=True).stdout)
v = sys.argv; sys.argv = ['x', 'nada']; sys.path.insert(0, '/tmp/lobo'); import lamina as LA; sys.argv = v
from PIL import Image, ImageDraw
im = Image.open('/tmp/lobo/L/familia.png').convert('RGB'); W, H = im.size; k = H/(2*DIST*math.tan(math.radians(FOV/2))); d = ImageDraw.Draw(im)
for n, x, z, *_, c in Q: px = W/2 + (x - MX)*k*DIST/(DIST - z); d.text((px, H - 58), n, font=LA.F(LA.C9, 52) if c else LA.mo(27, 700), fill=LA.OR if c else LA.TX, anchor='mm', stroke_width=4, stroke_fill=(14, 20, 44))
im.save('/tmp/lobo/Lobo_Feroz_5_Junto_a_los_demas.jpg', quality=90); print(im.size)
