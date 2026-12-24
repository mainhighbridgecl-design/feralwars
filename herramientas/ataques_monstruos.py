"""Qué hace en la pelea cada ataque del Sapo Ninja, el Lince Comando y el Halcón Piloto. De acá sale la tabla que usa el juego.

    python3 herramientas/ataques_monstruos.py          escribe juego/datos/ataques_monstruos.json y docs/ATAQUES_MONSTRUOS.md

Para cambiar el equilibrio se tocan los números de acá (daño, estado, segundos, espera) y se corre de nuevo: el juego lee el .json
(juego3d/combate/criatura_tecnica.gd) y el .md es la misma tabla para leerla. Los segundos `t` son los del clip (shinobi_ataques.py,
comando_ataques.py, piloto_ataques.py); `aviso` son segundos de verdad desde que empieza hasta el primer golpe: si el clip prepara más
rápido, el juego lo frena, y si prepara más lento, lo apura.

Reglas que revisa y que hacen fallar la herramienta si no se cumplen:
  - se puede esquivar: entre que apunta (y marca el suelo) y que pega hay al menos lo que se tarda en salir caminando + 0,47 s de reacción;
  - ningún golpe pasa de 2 veces su ataque (más que eso el servidor no lo cuenta);
  - ningún ataque solo deja al jugador sin mando más de 2 s (la misma cuenta de estados.gd).
"""
import json, math, os, struct, sys
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASO = 3.0          # bloques por segundo que camina un jugador
REACCION = .47      # segundos que tarda en darse cuenta (y un cuadro o dos de los que nadie es dueño)
PEGADO = .9         # lo más cerca que se le puede parar
CONTROL = ('aturdido', 'derribado', 'elevado', 'congelado', 'petrificado', 'aterrorizado')
RACHA_MAX = 2.0     # estados.gd


# ------------------------------------------------------------------------------ leer los modelos
class Glb:
    """Lo justo para saber dónde está una pieza en un segundo de un clip."""
    def __init__(s, ruta):
        b = open(os.path.join(RAIZ, 'arte3d/pruebas', ruta), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.B = b[28 + n:]; s.N = s.j['nodes']
        s.ix = {q['name']: i for i, q in enumerate(s.N)}; s.padre = {c: i for i, q in enumerate(s.N) for c in q.get('children', [])}; s.C = {a['name']: a for a in s.j['animations']}; s._p = {}
    def _leer(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(s.B, np.float32, a['count']*n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], n)
    def pistas(s, clip):
        if clip not in s._p: s._p[clip] = {(c['target']['node'], c['target']['path']): (s._leer(q['input'])[:, 0], s._leer(q['output'])) for c in s.C[clip]['channels'] for q in [s.C[clip]['samplers'][c['sampler']]]}
        return s._p[clip]
    def dura(s, clip): return max(float(x[-1]) for x, _ in s.pistas(clip).values())
    def _local(s, clip, i, t):
        from scipy.spatial.transform import Rotation, Slerp
        D, n = s.pistas(clip), s.N[i]; q = lambda c, r: np.array([np.interp(t, *(lambda x, y: (x, y[:, k]))(*D[(i, c)])) for k in range(3)]) if (i, c) in D else np.array(n.get(c, r), float)
        T, S = q('translation', [0, 0, 0]), q('scale', [1, 1, 1]); R = n.get('rotation', [0, 0, 0, 1])
        if (i, 'rotation') in D: x, y = D[(i, 'rotation')]; R = y[0] if len(x) == 1 else Slerp(x, Rotation.from_quat(y))(np.clip(t, x[0], x[-1])).as_quat()
        M = np.eye(4); M[:3, :3] = Rotation.from_quat(R).as_matrix()*S; M[:3, 3] = T; return M
    def mundo(s, clip, pieza, t):
        i = s.ix[pieza]; M = s._local(clip, i, t)
        while i in s.padre: i = s.padre[i]; M = s._local(clip, i, t) @ M
        return M
    def con_efectos(s):
        """Los clips que mueven piezas de «PielEfectos»."""
        fx = {i for i, q in enumerate(s.N) if q['name'].startswith('Fx')}; return sorted(c.replace('_loop', '') for c in s.C if any(i in fx and k == 'scale' and np.abs(y).max() > .05 for (i, k), (_, y) in s.pistas(c).items()))


# ------------------------------------------------------------------------------ cómo se escribe un ataque
def g(t, mult, *estados, forma='zona', r=.95, **k):
    """Un golpe en el segundo t. mult: veces su ataque. estados: (cuál, segundos, valor). forma: 'zona' = círculo donde apuntó; 'propio' = círculo
    alrededor suyo; 'franja' = línea recta desde él (largo, ancho = media franja). salta: se esquiva saltando. si: pega solo al que ya le pegó el
    golpe número `si`. reapunta: vuelve a apuntar antes de este golpe."""
    return dict(t=t, mult=mult, forma=forma, r=r, estados=[dict(zip(('tipo', 's', 'valor'), (*e, 0)[:3])) for e in estados], **k)

def ataque(clip, nombre, golpes, *, z, de, hasta, peso, espera, aviso, corta, esquiva, grupo='', vida=1.0, entra=1.2, viaja=None, despues=(), agarre=None, **k):
    """z: a cuántas medidas del modelo por delante pega. de, hasta: a qué distancia (bloques) lo elige. entra: cuánto se corre para calzar el golpe.
    viaja: (desde, hasta) segundos del clip en que se corre, si no es al apuntar. despues: [(segundo del clip, velocidad)]. corta: segundo del clip en
    que ya puede hacer otra cosa. vida: con qué parte de la vida se le desbloquea. grupo: los del mismo grupo se turnan y comparten la espera."""
    return dict(clip=clip, nombre=nombre, golpes=golpes, z=z, de=de, hasta=hasta, peso=peso, espera=espera, aviso=aviso, corta=corta, esquiva=esquiva, grupo=grupo, vida=vida, entra=entra, viaja=viaja, despues=list(despues), agarre=agarre, **k)


# ------------------------------------------------------------------------------ SAPO NINJA: engaña, aparece por detrás y pelea de lejos
SAPO = dict(id='sapo_ninja', nombre='Sapo Ninja', modelo='shinobi/Sapo_ninja.glb', rival=None, escala=1.45, raiz='Sapo', camina=.75, corre=4.9, corre_desde=1.9,
    ficha=dict(nivel=15, rango='normal', velocidad=2.6, alto=1.5, radio=.5, alcance=1.75), respiro=(.45, .95),
    gestos=dict(Espera_croac=3, Espera_medita=2, Espera_se_luce=2, Espera_almuerzo=2, Espera_tentacion=2, Espera_camuflaje=1.5, Espera_regano=1.5, Espera_jutsu_fallido=1), sorpresa=('Te_vio', 1.35, 1.9), gana=('Victoria', 1.0, 4.2), quieto=('Idle', 1.4),
    aparte={'Bloqueo_estrella': 'Gesto. Ya tiene la Sustitución para defenderse: dos defensas alargan la pelea sin sumar nada.'},
    ataques=dict(
        triple_corte=ataque('Triple_corte', 'Triple corte', [g(.62, .35), g(.94, .35), g(1.44, .6)], z=1.12, de=0, hasta=2.6, peso=3, espera=3.5, aviso=.85, corta=2.42, grupo='basico',
            esquiva='Da un paso atrás: cada corte avanza un poco.'),
        patada_giratoria=ataque('Patada_giratoria', 'Doble patada giratoria', [g(.50, .4), g(.86, .6, ('empujado', .3, 2.0))], z=1.12, de=0, hasta=2.4, peso=2, espera=3.5, aviso=.80, corta=1.62, grupo='basico',
            esquiva='Aléjate cuando se agacha.'),
        corte_fantasma=ataque('Corte_fantasma', 'Corte fantasma', [g(.80, 0, ('marcado', 3.0, 20), forma='franja', largo=3.6, ancho=.75), g(1.42, .4, si=0), g(1.49, .4, si=0), g(1.56, .5, si=0)], z=1.15, de=1.2, hasta=3.8, peso=2.5, espera=10, aviso=1.0, corta=2.35,
            esquiva='Sal hacia el lado de la línea marcada. El daño llega después: si te cruzó, ya es tarde.'),
        caida=ataque('Caida_del_cielo', 'Caída del cielo', [g(1.88, 1.5, ('derribado', .7), r=1.45)], z=1.15, de=2.2, hasta=7.5, peso=2.5, espera=12, aviso=1.65, corta=2.75, entra=6.0, viaja=(.74, 1.50),
            esquiva='Sal del círculo rojo antes de que caiga.'),
        bumeran=ataque('Estrella_bumeran', 'Estrella bumerán', [g(1.03, .6, forma='franja', largo=5.2, ancho=.65), g(1.72, .6, forma='franja', largo=5.2, ancho=.65)], z=1.15, de=1.8, hasta=5.0, peso=2.5, espera=8, aviso=1.05, corta=2.05, entra=.8, estira=2.6, piezas=['Estrella', 'Fx'],
            esquiva='Córrete de la línea y no vuelvas a entrar: pega de ida y de vuelta.'),
        rueda=ataque('Rueda_de_cuchillas', 'Rueda de cuchillas', [g(.86, .4, forma='franja', largo=3.8, ancho=.85), g(.96, .4, si=0), g(1.06, .4, si=0)], z=1.6, de=1.2, hasta=4.2, peso=2, espera=12, aviso=1.05, corta=3.25, abierto=(1.75, 3.25),
            esquiva='Quítate de la línea y pégale: queda mareado 1,5 s y recibe 25% más de daño.'),
        torbellino=ataque('Torbellino', 'Torbellino', [g(.80, .3, forma='propio', r=2.1), g(1.02, .3, forma='propio', r=2.1), g(1.26, .3, forma='propio', r=2.1), g(1.46, .4, ('empujado', .35, 2.5), forma='propio', r=2.1)], z=1.0, de=0, hasta=2.2, peso=1.2, espera=13, aviso=1.0, corta=2.3, entra=.2, cuando='atras',
            esquiva='Sal del círculo. Lo usa cuando le pegas por la espalda.'),
        lluvia=ataque('Lluvia_de_shurikens', 'Lluvia de shurikens', [g(.90, .2, r=1.15), g(.95, .2, ('veneno', 3.0, .5), r=1.15), g(1.0, .2, r=1.15), g(1.05, .2, r=1.15), g(1.10, .2, r=1.15)], z=1.15, de=1.8, hasta=5.2, peso=2.5, espera=9, aviso=1.0, corta=1.75, entra=.6, estira=2.7, piezas=['Fx'],
            esquiva='Muévete apenas salta. Si te toca, el veneno sigue 3 s.'),
        kunai=ataque('Kunai_explosivo', 'Kunai explosivo', [g(1.72, 1.2, ('elevado', .9, 1.8), r=1.75)], z=1.02, de=1.2, hasta=5.0, peso=2.2, espera=13, aviso=1.75, corta=2.72, entra=1.4, estira=2.6, piezas=['Fx'],
            esquiva='Aléjate del kunai clavado: explota un segundo después y te manda por el aire.'),
        emboscada=ataque('Emboscada', 'Bomba de humo', [g(1.26, 1.0, ('cegado', 3.0, 35))], z=1.12, de=.8, hasta=3.6, peso=2.2, espera=12, aviso=1.35, corta=2.35, entra=1.6, grupo='humo', oculto=(.46, .98),
            esquiva='Cuando desaparece, camina: sale por tu espalda en el lugar donde estabas.'),
        clones=ataque('Clones_de_sombra', 'Clones de sombra', [g(1.46, .35), g(1.66, .35), g(1.86, .35), g(2.32, .7)], z=1.12, de=.8, hasta=3.6, peso=3, espera=12, aviso=1.55, corta=3.2, entra=1.6, grupo='humo', vida=.6,
            esquiva='No te quedes donde estabas: los tres clones saltan a ese lugar.'),
        lenguetazo=ataque('Lenguetazo', 'Lengüetazo', [g(.66, .2, ('atraido', .22, 9.0), forma='franja', largo=5.4, ancho=.55), g(1.10, .8, ('aturdido', .7), si=0)], z=1.12, de=2.2, hasta=5.0, peso=2.5, espera=11, aviso=.90, corta=1.65, entra=.3, estira=3.0, piezas=['FxLengua'], trae=1.55,
            esquiva='Muévete de costado: la lengua va en línea recta. Si te agarra, te trae y te da un cabezazo.'),
        niebla=ataque('Niebla_venenosa', 'Niebla venenosa', [g(1.35, .3, ('veneno', 2.0, .4), r=1.55)], z=1.2, de=.8, hasta=3.2, peso=1.8, espera=16, aviso=1.35, corta=2.35, deja=dict(s=4.0, r=1.7, cada=.5, veneno=.12, freno=30),
            esquiva='No te quedes adentro: la nube dura 4 s, envenena y te frena 30%.'),
        croac=ataque('Croac_sonico', 'Croac sónico', [g(1.02, .7, ('empujado', .4, 3.2), ('frenado', 2.0, 35), r=1.6)], z=1.35, de=0, hasta=3.0, peso=1.5, espera=14, aviso=1.15, corta=1.95,
            esquiva='Ponte a su espalda: el grito sale solo hacia adelante.'),
        sustitucion=ataque('Sustitucion', 'Sustitución', [g(1.30, .8, r=1.1)], z=.95, de=0, hasta=5.5, peso=0, espera=15, aviso=1.35, corta=2.05, entra=3.5, viaja=(.45, 1.05), reaccion=.06,
            esquiva='Tu golpe fuerte le pega a un tronco. No lo repitas y muévete: vuelve a caer donde estás.'),
        invocacion=ataque('Invocacion', 'Invocación del Gran Ancestro', [g(1.98, 1.8, ('elevado', 1.1, 2.2), r=2.3)], z=1.15, de=0, hasta=5.0, peso=5, espera=26, aviso=2.3, corta=3.4, entra=1.6, vida=.45,
            esquiva='Corre fuera del círculo grande apenas aparece: es su golpe más fuerte.'),
    ))

# ------------------------------------------------------------------------------ LINCE COMANDO: de cerca, agarra, derriba y contraataca
LINCE = dict(id='lince_comando', nombre='Lince Comando', modelo='comando/Lince_comando.glb', rival='comando/Recluta_de_trapo.glb', escala=1.4, raiz='Lince', camina=.95, corre=3.65, corre_desde=1.9,
    ficha=dict(nivel=12, rango='minijefe', velocidad=3.2, alto=2.25, radio=.6, alcance=1.9), respiro=(.45, .95),
    gestos=dict(Pasa_revista=3, Flexiones=2.5, Armonica=2, Mariposa=2, Curita=1.5, Carta_de_mama=1.5, Mantita=1, Sombra=2), sorpresa=('Te_vio', 1.4, 2.4), gana=('Victoria', 1.0, 5.6), quieto=('Guardia', 1.0),
    aparte={'Escape_abrazo': 'Gesto. Necesita que lo abracen por la espalda, y un jugador no puede hacerlo.', 'Escape_ahorcamiento': 'Gesto. Necesita que lo ahorquen, y un jugador no puede hacerlo.',
            'Desarme': 'Gesto. Necesita que tengas un palo en la mano; el efecto de dejarte débil lo hace la Llave de brazo.', 'Emboscada': 'Entrada. Sale del arbusto cuando todavía no empieza la pelea.'},
    ataques=dict(
        combo=ataque('Combo_de_combate', 'Combo de combate', [g(.42, .25), g(.64, .25), g(.90, .3), g(1.20, .55, ('elevado', .8, 1.4))], z=1.07, de=0, hasta=2.7, peso=3, espera=4, aviso=.85, corta=2.0, grupo='basico',
            esquiva='Retrocede con el primer golpe: el gancho del final es el que te levanta.'),
        baja_y_alta=ataque('Patada_baja_y_alta', 'Patada baja y alta', [g(.62, .4, ('frenado', 2.5, 40)), g(1.16, .7)], z=1.05, de=0, hasta=2.7, peso=2.5, espera=4, aviso=.85, corta=1.85, grupo='basico',
            esquiva='Aléjate de la primera: es la que te deja lento.'),
        frontal=ataque('Patada_frontal', 'Patada frontal', [g(.66, .9, ('empujado', .35, 3.2))], z=1.05, de=0, hasta=2.7, peso=2, espera=7, aviso=.90, corta=1.55,
            esquiva='Hazte a un lado. Si te aleja, espera el Salto de lince.'),
        codo=ataque('Codo_giratorio', 'Codo giratorio', [g(.80, 1.0, ('aturdido', .9))], z=1.07, de=0, hasta=2.6, peso=1.8, espera=11, aviso=1.0, corta=1.65,
            esquiva='Te da la espalda para tomar impulso: ese es el momento de salir.'),
        defensa=ataque('Defensa_360', 'Defensa 360', [g(.62, .45, r=1.45), g(1.34, .55, ('debilitado', 3.0, 25), r=1.35)], z=.92, de=0, hasta=2.8, peso=1.6, espera=12, aviso=.55, corta=1.75, entra=.25, contra=dict(desde=.36, hasta=.55, dura=1.3, reduce=.7),
            esquiva='Deja de pegarle mientras tiene los brazos en alto.'),
        rodillazos=ataque('Rodillazos', 'Rodillazos', [g(.92, .3), g(1.30, .3), g(1.72, .6)], z=1.07, de=0, hasta=2.5, peso=1.8, espera=14, aviso=.95, corta=2.30, grupo='agarre', agarre=dict(t=.62, hasta=2.26, estado='aturdido', r=.95),
            esquiva='Sal antes de que te tome de la nuca. Si te agarra, no te suelta hasta el tercero.'),
        cadera=ataque('Lanzamiento_de_cadera', 'Lanzamiento de cadera', [g(1.52, 1.3, ('derribado', .7))], z=.95, de=0, hasta=2.5, peso=2, espera=14, aviso=.95, corta=2.45, grupo='agarre', agarre=dict(t=.55, hasta=1.52, estado='elevado', r=.95),
            esquiva='Sal de su alcance cuando abre los brazos.'),
        guadana=ataque('Guadana', 'Guadaña', [g(1.00, .5, ('derribado', 1.1)), g(1.80, .7, si=0)], z=.97, de=0, hasta=2.5, peso=1.8, espera=14, aviso=1.0, corta=2.35, grupo='agarre',
            esquiva='Da un paso atrás: si te bota, te remata en el suelo.'),
        llave=ataque('Llave_de_brazo', 'Llave de brazo', [g(1.30, .3), g(2.02, .25, ('debilitado', 5.0, 35)), g(2.32, .25)], z=.88, de=0, hasta=2.4, peso=1.5, espera=14, aviso=.95, corta=2.95, grupo='agarre', despues=[(.5, 1.12)], agarre=dict(t=.50, hasta=2.42, estado='derribado', r=.95),
            esquiva='Sal de su alcance cuando estira el brazo: pega poco, pero después tú pegas menos.'),
        barrida=ataque('Barrida_y_hachazo', 'Barrida y hachazo', [g(.74, .4, ('elevado', .72, 1.0), forma='propio', r=2.15, salta=1), g(1.44, .9, ('derribado', .5), si=0)], z=1.0, de=0, hasta=2.6, peso=2, espera=10, aviso=1.0, corta=2.3,
            esquiva='Salta: la barrida va por el suelo. Si te levanta, el talón te baja.'),
        rodeado=ataque('Rodeado', 'Rodeado', [g(.66, .5, forma='propio', r=2.4), g(1.30, .5, forma='propio', r=2.4), g(1.96, .5, ('empujado', .35, 3.0), forma='propio', r=2.4)], z=1.0, de=0, hasta=2.4, peso=1.0, espera=16, aviso=1.0, corta=2.5, entra=.2, cuando='atras',
            esquiva='Sal del círculo. Lo usa cuando le pegas por la espalda.'),
        tacle=ataque('Tacle', 'Tacle', [g(1.18, .7), g(1.66, .15), g(1.86, .15), g(2.06, .15), g(2.36, .25)], z=1.0, de=2.8, hasta=6.5, peso=2.8, espera=13, aviso=1.05, corta=2.95, entra=5.2, corre=9.0, agarre=dict(t=.72, hasta=2.44, estado='derribado', r=1.0),
            esquiva='Quítate de la línea cuando se agacha: corre derecho y no puede doblar.'),
        salto=ataque('Salto_de_lince', 'Salto de lince', [g(2.08, 1.5, ('derribado', .8), r=1.6)], z=1.07, de=3.0, hasta=8.0, peso=3, espera=10, aviso=1.75, corta=2.85, entra=6.5, viaja=(1.14, 1.92),
            esquiva='Sal del círculo antes de que caiga.'),
        furia=ataque('Furia_de_lince', 'Furia de lince', [g(1.16 + .105*i, .12) for i in range(11)] + [g(2.86, 1.1, ('marcado', 4.0, 20), r=1.1)], z=1.07, de=0, hasta=2.8, peso=6, espera=26, aviso=1.25, corta=3.7, vida=.4,
            esquiva='Sal de su alcance: no te sujeta. El zarpazo final te deja marcado, con 20% más de daño por 4 s.'),
    ))

# ------------------------------------------------------------------------------ HALCÓN PILOTO: pega y se va, desde el aire
HALCON = dict(id='halcon_piloto', nombre='Halcón Piloto', modelo='piloto/Halcon_piloto.glb', rival='piloto/Recluta_del_halcon.glb', escala=1.35, raiz='Halcon', camina=.70, corre=3.1, corre_desde=1.7,
    ficha=dict(nivel=11, rango='normal', velocidad=3.0, alto=1.75, radio=.5, alcance=1.8), respiro=(.45, .95),
    gestos=dict(Lentes_de_aviador=2.5, Se_peina=2, Plan_de_vuelo=2, Avioncito=2, Se_le_cayo_una_pluma=1.5, Saludo=2), sorpresa=('Te_vio', 1.4, 2.6), gana=('Victoria', 1.0, 7.0), quieto=('Guardia', 1.0),
    aparte={},
    ataques=dict(
        garras=ataque('Garras', 'Garras', [g(.56, .12), g(.70, .12), g(.84, .12), g(.98, .12), g(1.12, .12), g(1.44, .5, ('empujado', .3, 1.6))], z=.95, de=0, hasta=2.4, peso=3, espera=4, aviso=.85, corta=2.1, grupo='basico',
            esquiva='Retrocede cuando aletea en su lugar.'),
        aletazos=ataque('Aletazos', 'Aletazos', [g(.52, .25), g(.84, .25), g(1.16, .25), g(1.58, .4, ('empujado', .3, 1.6))], z=1.02, de=0, hasta=2.4, peso=2.5, espera=4, aviso=.85, corta=2.3, grupo='basico',
            esquiva='Da un paso atrás.'),
        picoteo=ataque('Picoteo', 'Picoteo', [g(.98 + .14*i, .08, *([('cegado', 3.0, 35)] if i == 0 else [])) for i in range(7)] + [g(2.20, .35)], z=.92, de=0, hasta=2.4, peso=1.8, espera=4, aviso=1.0, corta=3.0, grupo='basico',
            esquiva='Muévete: se para en el lugar donde estabas. Los picotazos te hacen fallar 35% de tus golpes.'),
        rafaga=ataque('Rafaga_de_plumas', 'Ráfaga de plumas', [g(.86, .15, r=.8), g(.92, .15, r=.8), g(.98, .15, r=.8), g(1.40, .15, r=.8, reapunta=1), g(1.46, .15, r=.8), g(1.52, .15, r=.8), g(2.16, .15, r=.8, reapunta=1), g(2.22, .15, r=.8), g(2.28, .2, r=.8)], z=2.5, de=2.2, hasta=6.5, peso=3, espera=7, aviso=1.0, corta=2.75, entra=.6, estira=1.9, piezas=['Fx'], despues=[(.98, .55)],
            esquiva='No pares de caminar: dispara tres veces y cada vez vuelve a apuntar.'),
        teledirigida=ataque('Pluma_teledirigida', 'Pluma teledirigida', [g(3.10, .9, ('aturdido', .7), r=.95)], z=2.55, de=2.2, hasta=7.0, peso=2.2, espera=13, aviso=2.4, corta=3.6, entra=.6, estira=2.0, piezas=['Fx'],
            esquiva='Guarda tu carrera para cuando la mira se pone roja: antes de eso te sigue.'),
        picada=ataque('Picada_supersonica', 'Picada supersónica', [g(2.90, 1.5, ('derribado', .8), r=1.6)], z=2.0, de=2.6, hasta=8.5, peso=2.6, espera=12, aviso=2.2, corta=5.35, entra=6.5, viaja=(1.0, 2.5), despues=[(3.1, 1.5)], grupo='picada',
            esquiva='Sal del círculo mientras cae.'),
        desde_el_sol=ataque('Desde_el_sol', 'Desde el sol', [g(2.72, 1.1, ('cegado', 3.0, 40), ('derribado', .5), r=1.5)], z=1.95, de=2.6, hasta=8.5, peso=2.2, espera=12, aviso=2.1, corta=4.55, entra=6.5, viaja=(.9, 2.3), despues=[(3.0, 1.6)], grupo='picada',
            esquiva='Mira el suelo y no al cielo: el círculo dice dónde cae.'),
        rasante=ataque('Pasada_rasante', 'Pasada rasante', [g(2.20, .9, ('derribado', .7), r=1.25)], z=2.0, de=1.8, hasta=6.0, peso=2.2, espera=10, aviso=1.75, corta=4.05, entra=3.5, viaja=(.7, 1.8), despues=[(2.4, 1.4)], grupo='pasada',
            esquiva='Sale por un costado y cruza rápido: camina hacia él o aléjate, no te quedes.'),
        tirabuzon=ataque('Tirabuzon', 'Tirabuzón', [g(1.46, 1.0, ('empujado', .4, 3.2), forma='franja', largo=5.0, ancho=.8)], z=2.1, de=1.8, hasta=5.0, peso=2.2, espera=10, aviso=1.30, corta=3.15, entra=1.5, despues=[(1.9, 1.3)], grupo='pasada',
            esquiva='Hazte a un lado de la línea.'),
        frenada=ataque('Frenada', 'Freno de aire', [g(1.66, .6, ('frenado', 3.0, 45), r=1.6)], z=1.9, de=1.4, hasta=4.8, peso=1.8, espera=13, aviso=1.5, corta=2.75, entra=1.8,
            esquiva='Aléjate del aro: si te toca quedas lento 3 s y te alcanza la Picada.'),
        rizo=ataque('Rizo_y_patada', 'Rizo y patada', [g(.84, .8, ('elevado', 1.0, 2.0))], z=.86, de=0, hasta=2.3, peso=2.2, espera=12, aviso=1.0, corta=2.1,
            esquiva='Se echa hacia atrás para dar la vuelta: aléjate ahí. Si te da, te manda por el aire.'),
        agarra=ataque('Agarra_y_suelta', 'Agarra y suelta', [g(.98, .2), g(4.36, 1.3)], z=1.0, de=0, hasta=2.6, peso=2, espera=18, aviso=1.15, corta=4.75, despues=[(1.0, 2.3), (3.3, 1.75)], agarre=dict(t=.98, hasta=4.36, estado='elevado', r=.95),
            esquiva='Muévete cuando sobrevuela tu cabeza: si te toma, te sube tres bloques y te suelta.'),
        vendaval=ataque('Vendaval', 'Vendaval', [g(t, .1, ('empujado', .25, .7), forma='franja', largo=5.6, ancho=1.5) for t in (.72, 1.06, 1.40, 1.74)] + [g(2.08, .5, ('empujado', .35, 2.5), forma='franja', largo=6.0, ancho=1.5)], z=1.75, de=0, hasta=3.6, peso=1.6, espera=14, aviso=1.2, corta=2.65, entra=.4,
            esquiva='Camina de costado o ponte a su espalda: el viento solo va hacia adelante.'),
        cabezazo=ataque('Cabezazo_de_casco', 'Cabezazo de casco', [g(1.14, .9, ('aturdido', .9))], z=1.5, de=1.0, hasta=3.4, peso=2, espera=12, aviso=1.15, corta=2.1, entra=1.4,
            esquiva='Baja la cabeza antes de correr: hazte a un lado.'),
        tonel=ataque('Tonel_y_aletazo', 'Tonel y aletazo', [g(1.56, .7, r=1.1)], z=.86, de=0, hasta=4.0, peso=0, espera=14, aviso=1.45, corta=2.65, entra=2.0, reaccion=.08,
            esquiva='Esquiva tu golpe fuerte girando y sale por tu espalda. Muévete después de pegarle.'),
        cortina=ataque('Cortina_de_humo', 'Cortina de humo', [g(.62, 0, ('cegado', 3.0, 40), forma='propio', r=2.2), g(2.96, .45, reapunta=1), g(3.44, .55)], z=1.5, de=0, hasta=3.4, peso=1.6, espera=17, aviso=.95, corta=4.05, entra=2.2, despues=[(.8, 1.7), (2.3, 1.0)], oculto=(1.5, 2.5),
            esquiva='Sal del humo o fallarás 40% de tus golpes. Después camina: aparece por detrás.'),
        eyeccion=ataque('Eyeccion', 'Eyección', [g(.98, .3, ('empujado', .35, 2.5), forma='propio', r=1.9), g(4.36, 1.4, ('derribado', .8), r=1.8, reapunta=1)], z=1.25, de=0, hasta=2.6, peso=4, espera=24, aviso=1.05, corta=5.05, entra=5.0, viaja=(1.3, 3.6), despues=[(1.3, 1.75), (4.0, 1.0)], vida=.5,
            esquiva='Aléjate cuando prende los cohetes, y sigue el círculo mientras baja en paracaídas.'),
        barrera=ataque('Barrera_del_sonido', 'Barrera del sonido', [g(2.34, .4, r=.95), g(3.42, .4, r=.95, reapunta=1), g(4.56, .4, r=.95, reapunta=1), g(6.24, 1.6, ('elevado', 1.2, 2.3), r=2.5, reapunta=1)], z=2.0, de=0, hasta=6.0, peso=6, espera=30, aviso=1.8, corta=7.25, entra=4.0, despues=[(4.7, 1.0)], vida=.4,
            esquiva='Cambia de lugar en cada pasada y corre lejos cuando sube: la caída alcanza dos bloques y medio.'),
    ))
MONSTRUOS = [SAPO, LINCE, HALCON]


# ------------------------------------------------------------------------------ las cuentas
class Reloj:
    """Pasa de segundos del clip a segundos de verdad, según a qué velocidad va cada tramo."""
    def __init__(s, tramos): s.T = sorted(tramos)
    def real(s, t): return sum((min(t, b) - a)/v for (a, v), b in zip(s.T, [q[0] for q in s.T[1:]] + [1e9]) if t > a)
    def clip(s, r):
        for (a, v), b in zip(s.T, [q[0] for q in s.T[1:]] + [1e9]):
            d = (b - a)/v
            if r <= d: return a + r*v
            r -= d

def salir(q, d):
    """Bloques que hay que caminar para salir de ese golpe, parado a `d` bloques de él."""
    return q['ancho'] if q['forma'] == 'franja' else max(.3, q['r'] - min(d, PEGADO)) if q['forma'] == 'propio' else q['r']

def control(a, rel):
    """Segundos sin mando que deja, como mucho, si pega todo: de la primera a la última vez, contando los huecos chicos como lo hace estados.gd."""
    I = [(rel.real(q['t']), rel.real(q['t']) + e['s']) for q in a['golpes'] for e in q['estados'] if e['tipo'] in CONTROL]
    if a['agarre']: I.append((rel.real(a['agarre']['t']), rel.real(a['agarre']['hasta'])))
    return (max(b for _, b in I) - min(x for x, _ in I)) if I else 0.0

def arma(M):
    A = Glb(M['modelo']); B = Glb(M['rival']) if M['rival'] else None; e = M['escala']; S = {}; usados = {a['clip'] for a in M['ataques'].values()}
    falta = [k for k in (M['aparte'] or {}) if k not in A.C]; assert not falta, falta
    for ident, a in M['ataques'].items():
        donde = f"{M['nombre']} · {a['nombre']}"; assert a['clip'] in A.C, donde
        ag = a['agarre']; t1 = min([a['golpes'][0]['t']] + ([ag['t']] if ag else [])); suelta = max(.05, t1 - .12); contra = a.get('contra')
        q0 = a['golpes'][0]; justo = (ag['r'] if ag else salir(q0, a['z']*e))/PASO + REACCION + .03
        if not contra: a['aviso'] = max(a['aviso'], round(justo, 2))
        rp = suelta/(a['aviso'] - .12); tramos = [(0.0, rp), (suelta, 1.0)] + [(t, v) for t, v in a['despues'] if t > suelta]
        if contra: tramos = [(0.0, 1.0), (contra['desde'], (contra['hasta'] - contra['desde'])/contra['dura']), (contra['hasta'], 1.0)]
        assert .4 <= rp <= 1.75 or contra, f'{donde}: prepara a {rp:.2f} de su velocidad'
        rel = Reloj(tramos); real = lambda t: rel.real(t); lejos = a['z']*e; fijas = []
        for i, q in enumerate(a['golpes']):
            assert q['mult'] <= 2.0, f'{donde}: pega {q["mult"]}'; q['r'] = round(q['r'], 2)
            if i and not q.get('reapunta'): continue
            t = t1 if i == 0 else q['t']; q0 = dict(q, r=ag['r'], forma='zona') if ag and i == 0 else q
            hace = [k for k in a['golpes'][i:] if k is q or (not k.get('reapunta') and 'si' not in k)] if False else [q0]; bl = max(salir(k, lejos) for k in hace); pide = bl/PASO + REACCION
            desde = 0.0 if i == 0 else real(a['golpes'][i - 1]['t']); hay = real(t) - desde
            if not contra: assert hay + 1e-6 >= pide, f'{donde}: el golpe del segundo {t} necesita avisar {pide:.2f} s y hay {hay:.2f}'
            ventana = pide if contra is None else .06; tf = rel.clip(real(t) - ventana) if not contra else contra['hasta'] + .005; va = a['viaja'] if a['viaja'] and (i == 0 or a['viaja'][0] > a['golpes'][i - 1]['t']) else (tf, t - .04)
            fijas.append(dict(t=round(max(.01, tf), 3), golpe=i, s=round(ventana, 2), va=[round(max(va[0], 0), 3), round(va[1], 3)]))
            if a['viaja'] and va is a['viaja']: fijas[-1]['sigue'] = 1          # empieza a acercarse antes de fijar el lugar
        c = control(a, rel); assert c <= RACHA_MAX + 1e-6, f'{donde}: deja sin mando {c:.2f} s'
        q = {k: v for k, v in a.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre', 'aviso')}; q.update(ritmos=[[round(x, 3), round(y, 3)] for x, y in tramos], fijas=fijas, aviso=round(real(t1), 2), dura=round(real(a['corta']), 2), sin_mando=round(c, 2))
        q['total'] = round(sum(k['mult'] for k in a['golpes']), 2)
        if ag:
            n = max(6, int((real(ag['hasta']) - real(ag['t']))*15)); from scipy.spatial.transform import Rotation; K = []; ant = None
            for r in np.linspace(real(ag['t']), real(ag['hasta']), n):
                t = rel.clip(r); W = B.mundo(a['clip'], 'Cadera', t); u = Rotation.from_matrix(W[:3, :3]/np.linalg.norm(W[:3, :3], axis=0)).as_quat()
                if ant is not None and u @ ant < 0: u = -u
                ant = u; K.append([round(float(x), 3) for x in (t, *W[:3, 3], *u)])
            q['agarre'] = dict(t=ag['t'], hasta=ag['hasta'], estado=ag['estado'], r=ag['r'], s=round(real(ag['hasta']) - real(ag['t']), 2), claves=K)
        S[ident] = q
    mv = {'normal': (1.0, 1.0, 1.0), 'minijefe': (4.0, 1.3, 4.0)}
    from importlib import import_module
    f = dict(M['ficha']); n, ra = f['nivel'], f['rango']; f.update(id=M['id'], nombre=M['nombre'], agresivo=True, enfriamiento=2.0 if ra == 'minijefe' else 1.6, reaparece=120 if ra == 'minijefe' else 25, escala=e, kit=M['id'], impulso=14.0)
    v = _stats(n, ra); f.update(v); sobran = [c for c in A.C if c not in usados and c not in M['aparte'] and any(c == k for k in _ATAQUES[M['id']])]; assert not sobran, sobran
    return dict(nombre=M['nombre'], ficha=f, raiz=M['raiz'], camina=M['camina'], corre=M['corre'], corre_desde=M['corre_desde'], respiro=M['respiro'], gestos=M['gestos'], sorpresa=M['sorpresa'], gana=M['gana'], quieto=M['quieto'], cadera=round(float(A.mundo('Idle_loop', 'Cadera', 0)[1, 3]), 3), con_efectos=[{'Golpe': 'Impacto', 'Golpe_fuerte': 'Impacto_fuerte'}.get(c, c) for c in A.con_efectos()], ataques=S, aparte=M['aparte'])

def _stats(nivel, rango):
    """Vida, ataque y experiencia de su nivel: las mismas cuentas de exportar_monstruos.py."""
    s = open(os.path.join(RAIZ, 'herramientas/exportar_monstruos.py'), encoding='utf-8').read(); i = s.index('def stats('); j = s.index('\n\n\n', i); k = s.index('MULT = '); esp = {}
    exec(s[k:s.index('\n', s.index('}', k))] if s[k:].split('\n', 1)[0].rstrip().endswith('{') else s[k:s.index('\n', k)], esp); exec(s[i:j], esp); return esp['stats'](nivel, rango)

def _nombres():
    import shinobi_ataques, comando_ataques, piloto_ataques
    import re; T = open(os.path.join(RAIZ, 'herramientas/shinobi_ataques.py'), encoding='utf-8').read(); return dict(sapo_ninja=sorted(set(re.findall(r"T_\['(\w+)'\]", T))), lince_comando=list(comando_ataques.ATQ), halcon_piloto=list(piloto_ataques.ATQ))

ES = {'aturdido': 'te aturde', 'derribado': 'te derriba', 'elevado': 'te eleva', 'empujado': 'te empuja', 'atraido': 'te trae', 'frenado': 'te frena', 'cegado': 'te ciega', 'debilitado': 'te debilita', 'marcado': 'te marca', 'veneno': 'te envenena'}
co = lambda x: f'{x:.2f}'.rstrip('0').rstrip('.').replace('.', ',')
def efecto(a):
    o = []
    if a.get('agarre'): o.append(f"te agarra {co(a['agarre']['s'])} s")
    lejos = [e['valor'] for q in a['golpes'] for e in q['estados'] if e['tipo'] == 'empujado']
    for q in a['golpes']:
        for e in q['estados']:
            t, s, v = e['tipo'], e['s'], e['valor']; x = ES[t]
            if t == 'empujado' and len(lejos) > 1: x += ' hasta'; v = sum(lejos)
            if t == 'veneno': x += f" {co(s)} s ({co(v)} de daño más)"
            else: x += f" {co(v)} bloque{'s' if v != 1 else ''}" if t == 'empujado' else '' if t == 'atraido' else f" {co(v)}% por {co(s)} s" if t in ('frenado', 'cegado', 'debilitado', 'marcado') else f" {co(s)} s" + (f" a {co(v)} bloque{'s' if v != 1 else ''} de alto" if t == 'elevado' else '')
            if x not in o: o.append(x)
    if a.get('deja'): o.append(f"deja una nube {co(a['deja']['s'])} s")
    if a.get('abierto'): o.append('después queda mareado')
    if a.get('contra'): o.append(f"frena {co(a['contra']['reduce']*100)}% de tu golpe y contesta")
    if a.get('reaccion'): o.insert(0, 'recibe solo un cuarto de tu golpe fuerte y contesta')
    return ', '.join(o) or 'solo daño'

def tabla(J):
    L = ['# Qué hace en la pelea cada ataque', '', 'Propuesta (24 dic 2026): los números los decide el dueño del juego. Sale de `herramientas/ataques_monstruos.py`; no editar a mano.', '',
         'Daño = veces el ataque del monstruo si pega todo. Aviso = segundos entre que empieza y que pega. Espera = segundos hasta que lo puede repetir.', '',
         '**Elevado:** te levanta del suelo. Subes, flotas y caes en el mismo lugar. Mientras dura no puedes moverte ni atacar, y te baja de la montura. La caída no quita vida: el daño es el del golpe. Vitalidad lo acorta, y no le entra al que es inmune o no se puede derribar.', '',
         '**La regla para no quedar sin jugar:** entre todos los monstruos, no te pueden dejar sin moverte más de 2 segundos seguidos. Cuando te recuperas quedas «firme» 3 segundos: los golpes te quitan vida, pero ninguno te aturde, eleva, derriba ni agarra. Además, el monstruo no empieza otro ataque mientras no te puedes mover. Entre jugadores no se aplica.', '']
    for i, M in J.items():
        f = M['ficha']; L += [f"## {M['nombre']} (nivel {f['nivel']}, {f['rango']}; vida {f['vida']}, ataque {f['ataque']})", '', f"{len(M['ataques'])} ataques con efecto" + (f", {len(M['aparte'])} {'queda' if len(M['aparte']) == 1 else 'quedan'} como gesto." if M['aparte'] else '.'), '', '| Ataque | Daño | Alcance | Aviso | Espera | Qué te hace | Cómo se esquiva |', '|---|---|---|---|---|---|---|']
        for a in M['ataques'].values():
            L.append(f"| {a['nombre']}{' (con menos de ' + co(a['vida']*100) + '% de vida)' if a['vida'] < 1 else ''} | {co(a['total'])} | {co(a['hasta'])} | {'al pegarle' if a.get('contra') else co(a['aviso']) + ' s'} | {co(a['espera'])} s | {efecto(a)} | {a['esquiva']} |")
        if M['aparte']: L += [''] + [f"- **{k.replace('_', ' ')}:** {v}" for k, v in M['aparte'].items()]
        L.append('')
    return '\n'.join(L)

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(RAIZ, 'herramientas')); _ATAQUES = _nombres(); J = {M['id']: arma(M) for M in MONSTRUOS}
    json.dump(J, open(os.path.join(RAIZ, 'juego/datos/ataques_monstruos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); open(os.path.join(RAIZ, 'docs/ATAQUES_MONSTRUOS.md'), 'w', encoding='utf-8').write(tabla(J))
    for i, M in J.items(): print(M['nombre'], len(M['ataques']), 'ataques', M['ficha']['vida'], M['ficha']['ataque'], '| sin mando, lo peor:', max((a['sin_mando'], a['nombre']) for a in M['ataques'].values()))
