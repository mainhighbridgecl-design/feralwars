"""Pasa los tiros del Beagle (beagle_tiros.py) a GDScript: juego3d/habilidades/tiros_beagle.gd.

    python3 herramientas/beagle_a_godot.py [salida.gd]

Es el mismo traductor del Labrador (labrador_a_godot.py) con las dos palabras nuevas del Beagle: la boca del arma y la mira. Así la película y el juego hacen exactamente lo mismo, y se corrigen en un solo lugar.
"""
import ast, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
import labrador_a_godot as L
L.METODO.update(_boca=L.VE, _mira=L.VE); L.MIEMBRO.update(forma=L.N, k0=L.N); L.AJENOS.update(('forma', 'k0'))
CABEZA = '''extends "res://juego3d/habilidades/recetas_esfinge.gd".Magia
## Cómo se mueven los quince tiros del Beagle rastreador y el ataque básico de sus tres armas. NO SE EDITA A MANO: lo escribe herramientas/beagle_a_godot.py a partir de herramientas/beagle_tiros.py,
## que es lo mismo que se ve en la película. Quién los lanza y dónde van las piezas está en recetas_beagle_rastreador.gd.
## Cada uno es una función que en cada cuadro dice dónde va cada pieza, con t desde que empieza el gesto y sale, el segundo en que lo suelta. _carga_*: lo que se junta mientras apunta.

const X := Vector3.RIGHT

var D := 6.0
var forma := 0                           # con qué arma es el ataque básico: 0 escopeta, 1 pistolas, 2 rifle
var k0 := 0                              # cuál de los tiros seguidos es'''
COLA = '''

# ---------------------------------------------------------------- lo que pone recetas_beagle_rastreador.gd

## La boca del arma cuando salió el tiro i (izq: la de la otra mano).
func _boca(_i: int, _t0: float, _izq: bool) -> Vector3:
	return Vector3(-0.15, 1.2, 1.2)


func _mira() -> Vector3:
	return Vector3(-0.15, 1.35, 0.8)


func _yo() -> Vector3:
	return O


func _el() -> Vector3:
	return c


## Hacia dónde está la cámara: lo que tiene cara se da vuelta para que se la vean.
func _cam(_p_: Vector3) -> float:
	return 0.0


## Un sonido, una sola vez.
func _son(clave: String, n: String, p: Vector3, db := 0.0, tono := 1.0) -> void:
	if not _hecho.has(clave):
		_hecho[clave] = true
		_suena(n, p, db, tono)


static func uno(p: Vector3) -> Vector3:
	return p.normalized() if p.length_squared() > 1e-12 else Vector3.UP
'''
def colores():
    """Los materiales de beagle_disparos.tabla, como los piden los sombreadores del juego: [cómo, color, ...]. En ella, solo los que cambian."""
    import beagle_disparos as BD; S_ = lambda x: x*12.92 if x <= .0031308 else 1.055*x**(1/2.4) - .055; FI = BD.FI; v3 = lambda q: 'Vector3(' + ', '.join('%.3f' % x for x in q) + ')'; D = []
    for ella in (False, True):
        d = {}
        for n, (k, q, e, *_) in BD.tabla(ella).items():
            if k == 'luz': d[n] = '["luz", %s]' % v3([x**.58*(.80 + .28*e) for x in q])
            elif k == 'mate': d[n] = '["mate", %s, %s, 0.75]' % (v3(q), v3(e))
            elif k == 'velo': d[n] = '["velo", %s, %.2f]' % (v3([x**.52 for x in q]), e)
            elif n.startswith('Haz'): d[n] = '["haz", %s]' % v3([S_(x*e*FI[n])*1.3 for x in q])
            elif n.startswith('Fulgor'): d[n] = '["fulgor", %s]' % v3([x*e*1.8*FI[n] for x in q])
            else: d[n] = '["borde", %s]' % v3([x*e*FI.get(n, 1.0) for x in q])
        D.append(d)
    R = ['## Los materiales de las piezas: [cómo, color, ...]. Los de luz, tal como se ven en pantalla (pasado 1,1 dejan resplandor); en los haces y los bordes, cuánto le suman a lo de atrás; en los mate, el color',
         '## (que multiplica al de cada punta) y la luz propia, lineales.', 'const MATERIAL := {'] + [f'\t"{n}": {x},' for n, x in D[0].items()] + ['}', '## Los que en ella son otros.', 'const DE_ELLA := {'] + [f'\t"{n}": {x},' for n, x in D[1].items() if x != D[0][n]] + ['}']; return '\n'.join(R)
def pasa():
    t = L.Trad(ast.parse(open(os.path.join(AQUI, 'beagle_tiros.py'), encoding='utf-8').read())); t.deduce(); S_ = [CABEZA.replace('const X := Vector3.RIGHT\n', 'const X := Vector3.RIGHT\n' + colores() + '\n')]
    for f in t.fn.values(): S_ += ['', ''] + t.funcion(f)
    return '\n'.join(S_) + '\n' + COLA, t
if __name__ == '__main__':
    g, t = pasa(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, '../juego3d/habilidades/tiros_beagle.gd'); open(sal, 'w', encoding='utf-8').write(g)
    print(sal, len(g.split('\n')), 'líneas', {f.n.name: {k: v for k, v in {**f.tipos, **f.vars}.items() if v in (None, '?')} for f in t.fn.values() if any(v in (None, '?') for v in {**f.tipos, **f.vars}.values())})
