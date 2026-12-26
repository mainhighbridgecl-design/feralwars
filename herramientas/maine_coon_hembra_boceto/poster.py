from escena import *; import sys
q = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
P = [(-2.3, 1.2, .60, 150, 1.05, .45), (2.5, 1.3, .60, 150, 1.05, -.5), (-1.9, -1.3, .8, 190, 1.15, .25), (1.6, -1.5, .9, 200, 1.15, -.25), (-3.3, .1, .7, 130, 1.2, .4), (3.3, -.1, .7, 130, 1.2, -.4), (0, -2.0, .9, 160, .95, 0), (-1.55, 2.75, .34, 60, .80, .5), (1.60, 2.75, .36, 60, .80, -.55)]
l = luces(clave=-38, el=54, az_sol=172, contra=1.25, bajo=.30)
im = toma([dict(m='cartel', giro=-30)], dict(giro=0, alt=-1, dist=6.3, mira=(.06, 1.32, 0), fov=33), int(1600*q), int(2240*q), P, 'cerro_p3', sol=(3.2, 9.4, -52), l=l); im.save(F.TMP + '/S/poster.png')
