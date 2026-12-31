"""Pasa los maleficios del Labrador (labrador_conjuros.py) a GDScript: juego3d/habilidades/conjuros_labrador.gd.

    python3 herramientas/labrador_a_godot.py [salida.gd]

Están escritos con pocas palabras a propósito (labrador_magia.py), y se traducen una por una: así la película y el juego hacen exactamente lo mismo, y se corrigen en un solo lugar.
Python no declara las variables y GDScript sí: se declara cada una en el bloque más chico que la usa, y los tipos se deducen (de lo que se le asigna y de con qué la llaman) para que ande rápido.
"""
import ast, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
F, N, VE, BA, ST, BO, AR = 'float', 'int', 'Vector3', 'Basis', 'String', 'bool', 'Array'
RET = dict(V=VE, dir_=VE, sd=VE, plano=VE, uno=VE, rx=BA, ry=BA, rz=BA, lleva=BA, minf=F, maxf=F, clampf=F, frac=F, lerpf=F, suave=F, nace=F, rapido=F, crece=F, rebota=F, entre=F, sin=F, cos=F, exp=F, sqrt=F, atan2=F, floor=F, abs=F, float=F, int=N, tam=N, largo=F, min=None, max=None)
MIEMBRO = dict(t=F, sale=F, vuela=F, a=VE, b=VE, c=VE, R=F, D=F, alto=F, ella=BO, golpes=AR, puntos=AR, lobos=AR, salida=F, mec=None, calidad=N, elemento=ST)
METODO = dict(_mano=VE, _luna=VE, _cara=VE, _yo=VE, _el=VE, _piso=F, _cam=F, _n=N, _az='Dado', _p=None, _q=None, _alumbra=None, _son=None)
AJENOS = set('quien que calidad t sale fin ritmo cargando vence a b c R vuela alto victima puntos golpes mec lanz elemento al_llegar ella del_arma D lobos salida name scale position rotation basis transform visible owner'.split())          # los nombres que ya tiene la clase
CONST = dict(O='O', X='X', Y='Y', Z='Z', I='I', TAU='TAU', PI='PI'); TCONST = dict(O=VE, X=VE, Y=VE, Z=VE, I=BA, TAU=F, PI=F)

class Fn:
    def __init__(s, n, suelta): s.n, s.suelta, s.args = n, suelta, [a.arg for a in n.args.args][0 if suelta else 1:]; s.tipos, s.ret = {a: None for a in s.args}, None; s.vars = {}
def une(a, b): return b if a is None else a if b is None or a == b else F if {a, b} == {F, N} else '?'

class Trad:
    def __init__(s, arbol):
        s.fn = {}
        for n in arbol.body:
            if isinstance(n, ast.FunctionDef): s.fn[n.name] = Fn(n, True)
            elif isinstance(n, ast.ClassDef):
                for m in n.body:
                    if isinstance(m, ast.FunctionDef): s.fn[m.name] = Fn(m, False)
    # ------------------------------------------------------------------ los tipos
    def tipo(s, e, f):
        T = lambda x: s.tipo(x, f)
        if isinstance(e, ast.Constant): return {bool: BO, int: N, float: F, str: ST}.get(type(e.value))
        if isinstance(e, ast.Name): return TCONST.get(e.id) if e.id in TCONST and e.id not in f.vars else f.vars.get(e.id) or f.tipos.get(e.id)
        if isinstance(e, ast.Attribute):
            if isinstance(e.value, ast.Name) and e.value.id == 's': return MIEMBRO.get(e.attr)
            return F if e.attr in 'xyz' else None
        if isinstance(e, ast.UnaryOp): return BO if isinstance(e.op, ast.Not) else T(e.operand)
        if isinstance(e, (ast.Compare,)): return BO
        if isinstance(e, ast.BoolOp): return BO
        if isinstance(e, ast.IfExp): return une(T(e.body), T(e.orelse))
        if isinstance(e, ast.List): return AR
        if isinstance(e, ast.Subscript):
            if isinstance(e.value, ast.List):
                t = None
                for x in e.value.elts: t = une(t, T(x))
                return t
            return None
        if isinstance(e, ast.BinOp):
            a, b = T(e.left), T(e.right); o = e.op
            if a == ST and isinstance(o, (ast.Mod, ast.Add)): return ST
            if isinstance(o, ast.MatMult): return BA if b == BA else VE if b == VE else None
            if VE in (a, b): return VE
            if isinstance(o, (ast.Div, ast.Pow)): return F if a in (F, N, None) and b in (F, N, None) and not (a is None and b is None) else None
            if a in (F, N) and b in (F, N): return F if F in (a, b) else N
            return None
        if isinstance(e, ast.Call):
            if isinstance(e.func, ast.Name):
                if e.func.id == 'lv': return T(e.args[0])
                return RET.get(e.func.id) if e.func.id in RET else s.fn[e.func.id].ret if e.func.id in s.fn else None
            if isinstance(e.func, ast.Attribute):
                if e.func.attr in ('randf', 'randf_range'): return F
                if isinstance(e.func.value, ast.Name) and e.func.value.id == 's': return METODO[e.func.attr] if e.func.attr in METODO else s.fn[e.func.attr].ret
        return None
    def deduce(s):
        for _ in range(8):
            for f in s.fn.values():
                for d, a in zip(f.n.args.defaults[::-1], f.args[::-1]): f.tipos[a] = une(f.tipos[a], s.tipo(d, f))
                nuevas = {}
                for n in ast.walk(f.n):
                    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name): k = n.targets[0].id; nuevas[k] = une(nuevas.get(k), s.tipo(n.value, f) or ('?' if _ > 5 else None))
                    elif isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name): k = n.target.id; nuevas[k] = une(nuevas.get(k), s.tipo(n.value, f))
                    elif isinstance(n, ast.For): k = n.target.id; nuevas[k] = une(nuevas.get(k), N if isinstance(n.iter, ast.Call) else '?')
                    elif isinstance(n, ast.Return) and n.value is not None: f.ret = une(f.ret, s.tipo(n.value, f))
                for k, v in nuevas.items():
                    if k not in f.args: f.vars[k] = v if v else f.vars.get(k)
                    else: f.tipos[k] = une(f.tipos[k], v)
                for n in ast.walk(f.n):
                    if isinstance(n, ast.Call):
                        g = s.fn.get(n.func.id if isinstance(n.func, ast.Name) else n.func.attr)
                        if g is not None:
                            assert not n.keywords, ast.unparse(n)
                            for a, x in zip(g.args, n.args): g.tipos[a] = une(g.tipos[a], s.tipo(x, f))
    # ------------------------------------------------------------------ las expresiones
    def nom(s, k, f): return f.nuevo.get(k, k)
    def ex(s, e, f):
        X = lambda x: s.ex(x, f)
        if isinstance(e, ast.Constant):
            v = e.value; return ('true' if v else 'false') if isinstance(v, bool) else json.dumps(v, ensure_ascii=False) if isinstance(v, str) else repr(v)
        if isinstance(e, ast.Name): return s.nom(e.id, f)
        if isinstance(e, ast.Attribute): return e.attr if isinstance(e.value, ast.Name) and e.value.id == 's' else f'{s.solo(e.value, f)}.{e.attr}'
        if isinstance(e, ast.UnaryOp): return ('not ' if isinstance(e.op, ast.Not) else '-') + s.par(e.operand, f)
        if isinstance(e, ast.Compare):
            assert len(e.ops) == 1, ast.unparse(e); o = {ast.Lt: '<', ast.LtE: '<=', ast.Gt: '>', ast.GtE: '>=', ast.Eq: '==', ast.NotEq: '!=', ast.In: 'in', ast.NotIn: 'not in'}[type(e.ops[0])]; d = e.comparators[0]; return f'{s.par(e.left, f)} {o} {X(ast.List(d.elts, ast.Load())) if isinstance(d, ast.Tuple) else s.par(d, f)}'
        if isinstance(e, ast.BoolOp): return (' and ' if isinstance(e.op, ast.And) else ' or ').join(s.par(v, f) for v in e.values)
        if isinstance(e, ast.IfExp): return f'({X(e.body)} if {X(e.test)} else {X(e.orelse)})'
        if isinstance(e, ast.List): return '[' + ', '.join(X(x) for x in e.elts) + ']'
        if isinstance(e, ast.Dict): return '{' + ', '.join(f'{X(k)}: {X(v)}' for k, v in zip(e.keys, e.values)) + '}'
        if isinstance(e, ast.Subscript): return f'{X(e.value)}[{X(e.slice)}]'
        if isinstance(e, ast.BinOp):
            o = e.op; a, b = s.par(e.left, f, o, False), s.par(e.right, f, o, True)
            if isinstance(o, ast.Pow): return f'pow({X(e.left)}, {X(e.right)})'
            if isinstance(o, ast.Div): return f'{a} / {b}' if s.tipo(e.right, f) == F or s.tipo(e.left, f) in (F, VE) else f'{a} / float({X(e.right)})'
            return f"{a} {({ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.MatMult: '*', ast.Mod: '%'})[type(o)]} {b}"
        if isinstance(e, ast.Call):
            A = [X(a) for a in e.args]; assert not e.keywords, ast.unparse(e)
            if isinstance(e.func, ast.Name):
                n = e.func.id
                if n == 'V': return 'Vector3(' + ', '.join(A) + ')'
                if n == 'lv': return f'{s.solo(e.args[0], f)}.lerp({A[1]}, {A[2]})'
                if n == 'frac': return f'fposmod({A[0]}, 1.0)'
                if n == 'largo': return f'{s.solo(e.args[0], f)}.length()'
                if n == 'tam': return f'{s.solo(e.args[0], f)}.size()'
                if n == 'abs': return f'absf({A[0]})'
                if n == 'float' and s.tipo(e.args[0], f) == F: return A[0]
                assert n in RET or n in s.fn or n == 'range', n; return f"{n}({', '.join(A)})"
            p = e.func.value; return (f'{e.func.attr}(' if isinstance(p, ast.Name) and p.id == 's' else f'{X(p)}.{e.func.attr}(') + ', '.join(A) + ')'
        raise SystemExit('no sé pasar: ' + ast.unparse(e))
    def solo(s, e, f): x = s.ex(e, f); return f'({x})' if isinstance(e, (ast.BinOp, ast.UnaryOp, ast.IfExp, ast.Compare, ast.BoolOp)) and not (x.startswith('(') and x.endswith(')') and x.count('(') == 1) else x      # lo que lleva un punto detrás: entero entre paréntesis
    def par(s, e, f, o=None, der=False):
        """Con paréntesis si hacen falta."""
        t = s.ex(e, f)
        if isinstance(e, (ast.IfExp, ast.Constant, ast.Name, ast.Call, ast.Attribute, ast.Subscript, ast.List)): return f'({t})' if isinstance(e, ast.Constant) and isinstance(e.value, (int, float)) and e.value < 0 else t
        if isinstance(e, ast.UnaryOp) and o is not None and not der and not isinstance(e.op, ast.Not): return t
        if isinstance(e, ast.BinOp):
            if isinstance(e.op, ast.Pow): return t
            fu = lambda q: 1 if isinstance(q, (ast.Add, ast.Sub)) else 2
            if o is not None and (fu(e.op) > fu(o) or (fu(e.op) == fu(o) and not der)): return t
            if o is None: return t if True else f'({t})'
        if o is None and isinstance(e, ast.Compare): return t
        return f'({t})'
    # ------------------------------------------------------------------ las líneas
    def ocurre(s, cuerpo, k):
        """Qué líneas de este bloque nombran a k."""
        return [i for i, n in enumerate(cuerpo) if any(isinstance(q, ast.Name) and q.id == k for q in ast.walk(n))]
    def bloque(s, cuerpo, f, na, por_declarar):
        """por_declarar: las variables cuyo bloque más chico es este o uno de adentro."""
        S_ = []; ind = '\t'*na; aqui, adentro = {}, {}
        for k in por_declarar:
            oc = s.ocurre(cuerpo, k)
            if not oc: continue
            n = cuerpo[oc[0]]
            if len(oc) == 1 and isinstance(n, ast.For) and n.target.id == k: adentro.setdefault(oc[0], set())           # la del for se declara sola
            elif len(oc) > 1 and all(isinstance(cuerpo[i], ast.For) and cuerpo[i].target.id == k for i in oc): pass
            elif len(oc) == 1 and isinstance(n, (ast.If, ast.For)) and not (isinstance(n, ast.If) and (any(isinstance(q, ast.Name) and q.id == k for q in ast.walk(n.test)) or (s.ocurre(n.body, k) and s.ocurre(n.orelse, k)))): adentro.setdefault(oc[0], set()).add(k)
            else: aqui[k] = oc[0]
        dec = {}
        for k, i in aqui.items(): dec.setdefault(i, []).append(k)
        f.vivas = getattr(f, 'vivas', set()) | set(aqui)
        for i, n in enumerate(cuerpo):
            propia = None
            for k in dec.get(i, []):
                if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == k: propia = k
                else: S_.append(f'{ind}var {s.nom(k, f)}{s.anota(f.vars.get(k))}')
            ad = adentro.get(i, set())
            if isinstance(n, ast.Expr):
                if isinstance(n.value, ast.Constant): continue
                S_.append(ind + s.ex(n.value, f))
            elif isinstance(n, ast.Assign):
                t = n.targets[0]; v = s.ex(n.value, f); v = v[1:-1] if isinstance(n.value, ast.IfExp) else v
                if propia: S_.append(f'{ind}var {s.nom(propia, f)}{s.anota(f.vars.get(propia))} = {v}')
                else: S_.append(f'{ind}{s.ex(t, f)} = {v}')
            elif isinstance(n, ast.AugAssign): S_.append(f"{ind}{s.ex(n.target, f)} {({ast.Add: '+', ast.Sub: '-', ast.Mult: '*'})[type(n.op)]}= {s.ex(n.value, f)}")
            elif isinstance(n, ast.Return): S_.append(ind + 'return' + (' ' + (lambda v: v[1:-1] if isinstance(n.value, ast.IfExp) else v)(s.ex(n.value, f)) if n.value is not None else ''))
            elif isinstance(n, (ast.Continue, ast.Break)): S_.append(ind + ('continue' if isinstance(n, ast.Continue) else 'break'))
            elif isinstance(n, ast.If):
                S_.append(f'{ind}if {s.ex(n.test, f)}:'); S_ += s.bloque(n.body, f, na + 1, ad); o = n.orelse
                while len(o) == 1 and isinstance(o[0], ast.If): S_.append(f'{ind}elif {s.ex(o[0].test, f)}:'); S_ += s.bloque(o[0].body, f, na + 1, ad); o = o[0].orelse
                if o: S_.append(f'{ind}else:'); S_ += s.bloque(o, f, na + 1, ad)
            elif isinstance(n, ast.For):
                k = n.target.id; it = n.iter; de = s.ex(it.args[0], f) if isinstance(it, ast.Call) and len(it.args) == 1 else s.ex(it, f)
                if k in f.vivas: S_.append(f'{ind}for {s.nom(k, f)}__ in {de}:'); S_.append(f'{ind}\t{s.nom(k, f)} = {s.nom(k, f)}__')
                else: S_.append(f'{ind}for {s.nom(k, f)} in {de}:')
                S_ += s.bloque(n.body, f, na + 1, ad)
            else: raise SystemExit('no sé pasar: ' + ast.unparse(n))
        return S_ or [ind + 'pass']
    def anota(s, t): return f': {t}' if t in (F, N, VE, BA, ST, BO, AR) else ''
    def funcion(s, f):
        f.nuevo = {k: k + '_' for k in list(f.vars) + f.args if k in AJENOS and k not in CONST}; doc = ast.get_docstring(f.n); L = ['## ' + x.strip() for x in doc.split('\n')] if doc else []; d = dict(zip(f.args[::-1], f.n.args.defaults[::-1]))
        A = ', '.join(f'{s.nom(a, f)}{s.anota(f.tipos[a])}' + (f' = {s.ex(d[a], f)}' if a in d else '') for a in f.args); L.append(f"{'static ' if f.suelta else ''}func {f.n.name}({A}) -> {f.ret if f.ret in (F, N, VE, BA, ST, BO, AR) else 'Variant' if f.ret else 'void'}:")
        return L + s.bloque(f.n.body, f, 1, [k for k in f.vars if k not in f.args])

CABEZA = '''extends "res://juego3d/habilidades/recetas_esfinge.gd".Magia
## Cómo se mueven los quince maleficios del Labrador brujo y el tiro de su báculo. NO SE EDITA A MANO: lo escribe herramientas/labrador_a_godot.py a partir de herramientas/labrador_conjuros.py,
## que es lo mismo que se ve en la película. Quién los lanza y dónde van las piezas está en recetas_labrador_brujo.gd.
## Cada uno es una función que en cada cuadro dice dónde va cada pieza, con t desde que empieza el gesto y sale, el segundo en que lo suelta. _carga_*: lo que se junta mientras lo carga.

const X := Vector3.RIGHT

var D := 6.0                             # cuánto dura lo que dura
var lobos: Array = []                    # la manada: [dónde, hacia dónde mira, cuánto corre (0 a 1), cuándo mordió, en qué parte del paso va]
var salida := 0.0'''
COLA = '''

# ---------------------------------------------------------------- lo que pone recetas_labrador_brujo.gd

func _luna() -> Vector3:
	return _cubo()


func _cara() -> Vector3:
	return Vector3(0, 1.6, 0.4)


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
    """Los materiales de labrador_maleficios.tabla, como los piden los sombreadores del juego: [cómo, color, ...]. En ella, solo los que cambian."""
    import labrador_maleficios as LM; S_ = lambda x: x*12.92 if x <= .0031308 else 1.055*x**(1/2.4) - .055; FI = dict(HazS=.50, HazA=.38, HazE=.38, HazP=.42, FulgorS=.42, FulgorA=.55, FulgorP=.30, BordeE=.75); v3 = lambda q: 'Vector3(' + ', '.join('%.3f' % x for x in q) + ')'; D = []
    for ella in (False, True):
        d = {}
        for n, (k, q, e) in LM.tabla(ella).items():
            if k == 'luz': d[n] = '["luz", %s]' % v3([x**.58*(.80 + .28*e) for x in q])
            elif k == 'mate': d[n] = '["mate", %s, %s, 0.75]' % (v3(q), v3(e))
            elif k == 'velo': d[n] = '["velo", %s, %.2f]' % (v3([x**.52 for x in q]), e)
            elif n.startswith('Haz'): d[n] = '["haz", %s]' % v3([S_(x*e*FI[n])*1.3 for x in q])
            elif n.startswith('Fulgor'): d[n] = '["fulgor", %s]' % v3([x*e*1.8*FI[n] for x in q])
            else: d[n] = '["borde", %s]' % v3([x*e*FI.get(n, 1.0) for x in q])
        D.append(d)
    L = ['## Los materiales de las piezas: [cómo, color, ...]. Los de luz, tal como se ven en pantalla (pasado 1,1 dejan resplandor); en los haces y los bordes, cuánto le suman a lo de atrás; en los mate, el color y',
         '## la luz propia, lineales.', 'const MATERIAL := {'] + [f'\t"{n}": {x},' for n, x in D[0].items()] + ['}', '## Los que en ella son otros.', 'const DE_ELLA := {'] + [f'\t"{n}": {x},' for n, x in D[1].items() if x != D[0][n]] + ['}']; return '\n'.join(L)
def pasa():
    t = Trad(ast.parse(open(os.path.join(AQUI, 'labrador_conjuros.py'), encoding='utf-8').read())); t.deduce(); S_ = [CABEZA.replace('const X := Vector3.RIGHT\n', 'const X := Vector3.RIGHT\n' + colores() + '\n')]
    for f in t.fn.values(): S_ += ['', ''] + t.funcion(f)
    return '\n'.join(S_) + '\n' + COLA, t
if __name__ == '__main__':
    g, t = pasa(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, '../juego3d/habilidades/conjuros_labrador.gd'); open(sal, 'w', encoding='utf-8').write(g)
    print(sal, len(g.split('\n')), 'líneas', {f.n.name: {k: v for k, v in {**f.tipos, **f.vars}.items() if v in (None, '?')} for f in t.fn.values() if any(v in (None, '?') for v in {**f.tipos, **f.vars}.values())})
