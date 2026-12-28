"""lamina.py salida [poster armadura sin comparacion]: el póster, las dos láminas y la comparación del segundo diseño."""
import sys, os; A = os.path.dirname(os.path.abspath(__file__)); L1 = os.path.join(os.path.dirname(A), 'esfinge_boceto'); sys.path[:0] = [L1]; N = sys.argv[2:] or ['poster', 'armadura', 'sin', 'comparacion']; SAL = sys.argv[1]
src = open(L1 + '/lamina.py').read(); src = src[:src.index("N = sys.argv[2:]")].replace("'/S/'", "'/S2/'"); exec(compile(src, 'lamina_base', 'exec'))
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .34*np.clip((.30 - y)/.30, 0, 1) - .60*np.clip((y - .90)/.10, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600
    titulo(im, (W//2, int(170*k)), 'ESFINGE', F(int(262*k)), g=int(13*k), sombra=int(20*k)); titulo(im, (W//2, int(352*k)), 'los magos de los gatos', F(int(92*k)), (255, 254, 244), (255, 232, 176), g=int(8*k), sombra=int(12*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'SEGUNDO DISEÑO  ·  BOCETO', font=mo(int(40*k), 700), fill=(240, 242, 255), anchor='mm'); im.save(SAL + '/Esfinge_diseno_2_Poster.jpg', quality=93); print(im.size)
def armadura():
    o, y = hoja('ESFINGE, CON ARMADURA', 'Segundo diseño: él y ella, los magos de los gatos')
    y = tres(o, y, (('el', 'Él, de frente', 'Capucha de mago con la punta quebrada, pelerina\nde placas, la luna en un hombro y el sol en el otro.'), ('el_e', 'Como lo ves al jugar', 'El farol cuelga de la punta. La capa lleva el ojo,\nlas fases de la luna y el tajo para la cola.'), ('el_m', 'Bola de fuego', 'Sale de su palma, con el sello en el suelo. Las rayas\nde su cola se encienden al lanzar.')))
    y = tres(o, y, (('ella', 'Ella, de frente', 'Toda ella es un loto: capucha, hombros, pelerina\ny falda de pétalos, cada uno con filo de oro.'), ('ella_e', 'Como la ves al jugar', 'Un velo de hojas, la capa abierta y dos cintas\nque flotan a los lados.'), ('ella_m', 'Lanza de hielo', 'Baja la magia desde su vara hasta la mano, y a\nsus pies crece un anillo de cristales.')))
    y = cuatro(o, y, (('cara', 'Capucha', 'El tercer ojo entre alas de oro. Las\norejas salen por sus propios aros.'), ('baston', 'Bastón', 'Raíces que abrazan una esfera de\naros, con el cubo de fuego adentro.'), ('astro', 'Hombros', 'Tres filas de placas montadas, y\nel sol y la luna de metal macizo.'), ('cinto', 'Falda y cinto', 'Tres frascos, el grimorio con\ncadena y la estola con sus signos.')))
    y = cuatro(o, y, (('ella_cara', 'Capucha de ella', 'Dos coronas de pétalos le enmarcan\nla cara, con cadenas y aros.'), ('vara', 'Bastón de ella', 'La luna con campanitas, un loto\ny el cubo rosado de siempre.'), ('loto', 'Velo', 'Cinco hojas con nervio de oro, una\nsobre otra, y el ojo en la capa.'), ('petalos', 'Túnica y falda', 'Corsé con lazos y cuatro vueltas\nde pétalos sobre la enagua.')))
    o = o.crop((0, 0, W, y - S_ + M)); o.save(SAL + '/Esfinge_diseno_2_Con_armadura.jpg', quality=90); print(o.size)
def sin():
    o, y = hoja('ESFINGE, SIN ARMADURA', 'Segundo diseño: sin equipo no llevan nada, solo su piel')
    y = cuatro(o, y, (('el_s', 'Él, de frente', 'Músculos y pliegues de verdad, manos\ny patas malva, cola con anillos.'), ('el_se', 'Él, por detrás', 'Las rayas son la tinta de sus hechizos:\nes lo que tiene en vez de pelaje.'), ('ella_s', 'Ella, de frente', 'Más fina, con las rayas magenta,\npestañas largas y bigotes en rulo.'), ('ella_se', 'Ella, por detrás', 'Rombos por el espinazo y la cola que\ntermina en pincel, como la de él.')), 860)
    w2 = (W - 2*M - S_)//2
    for (a, t, x), (b, u, z) in ((('el_sc', 'La cara de él', 'Ceño de tinta, bigotes largos de mago y un colmillo.'), ('ella_sc', 'La cara de ella', 'Párpados pintados por su propia piel y bigotes en rulo.')), (('piel', 'La piel', 'Costillas, omóplatos y pliegues esculpidos, no pintados.'), ('pincel', 'La cola de pincel', 'La punta de pelo es un pincel mojado en tinta.'))): caja(o, I(a), M, y, w2, 760, t, x, tt=34, tx=25); caja(o, I(b), M + w2 + S_, y, w2, 760, u, z, tt=34, tx=25); y += 760 + S_
    ImageDraw.Draw(o).text((W//2, y + 34), 'El porte, al lado de los Maine Coon', font=mo(40, 800), fill=OR, anchor='mm'); y += 78; y = ancha(o, y, 'porte', ((.232, 'Maine Coon\n2,3 bloques'), (.412, 'Maine Coon hembra\n2,2 bloques'), (.602, 'Esfinge\n2,0 bloques'), (.785, 'Esfinge hembra\n1,9 bloques')))
    o = o.crop((0, 0, W, y - S_ + M)); o.save(SAL + '/Esfinge_diseno_2_Sin_armadura.jpg', quality=90); print(o.size)
def comparacion():
    o, y = hoja('LOS DOS DISEÑOS', 'Al lado de los Maine Coon, con la misma luz y la misma cámara'); d = ImageDraw.Draw(o)
    for n, t in (('c_con', 'Con armadura'), ('c_con_e', 'Con armadura, por detrás'), ('c_sin', 'Sin armadura'), ('c_sin_e', 'Sin armadura, por detrás')):
        d.text((W//2, y + 30), t, font=mo(40, 800), fill=OR, anchor='mm'); y += 70; y = ancha(o, y, n, ((.225, 'LOS MAINE COON'), (.478, 'DISEÑO 1'), (.765, 'DISEÑO 2')), 820) + 6
    o = o.crop((0, 0, W, y - S_ + M)); o.save(SAL + '/Esfinge_diseno_2_Comparacion.jpg', quality=90); print(o.size)
for n in N: globals()[n]()
