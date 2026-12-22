"""Fotos de un modelo .glb en el Godot DE VERDAD: mismo motor, mismo renderizador (Compatibility) y misma luz del juego.

    python3 herramientas/foto_godot.py modelo.glb salida.jpg [Clip:segundo:giro:altura:distancia[:foco_y] ...] [--sin-gato]

    ej.: python3 herramientas/foto_godot.py arte3d/pruebas/leon_alba/Leon_del_Alba.glb /tmp/foto.jpg Idle:0.4:-35:12:12 Rugido:1.14:-30:10:11

giro y altura en grados: giro 0 = de frente, -35 = tres cuartos, -90 = de perfil mirando a la derecha. Al lado queda el Maine Coon del
juego, para la escala. También dice qué clips y qué materiales importó Godot, con el color final de lo que brilla.

La primera vez baja el Godot oficial de GitHub (revisa la suma SHA-512) a /tmp/godot. Necesita xvfb-run. Godot le quita «_loop» al
nombre de los clips y los marca como bucle: acá se puede escribir con o sin el sufijo.
"""
import hashlib, json, math, os, shutil, subprocess, sys, zipfile
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get('GODOT_DIR', '/tmp/godot'); NOM = 'Godot_v4.8-stable_linux.x86_64'; BIN = os.path.join(BASE, NOM)
URL = f'https://github.com/godotengine/godot/releases/download/4.8-stable/{NOM}.zip'
SHA = '3b56f9fe8f0ea24c9af9ed820d6f7897664aef4aa0fba5fa8cfc2ed6022782bba1a7a1ca69b940e680b0e942b3e154c651db1609c9eb9c96f31f2fad8352193b'

PROYECTO = '''config_version=5
[application]
config/name="foto"
config/features=PackedStringArray("4.8", "GL Compatibility")
[rendering]
renderer/rendering_method="gl_compatibility"
[display]
window/size/viewport_width=1280
window/size/viewport_height=720
'''

# la luz es la de juego3d/escenas/principal3d.tscn
GUION = '''extends SceneTree
func luz() -> void:
	var a := Environment.new()
	a.background_mode = Environment.BG_COLOR
	a.background_color = Color(0.52, 0.70, 0.90)
	a.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	a.ambient_light_color = Color(0.71, 0.77, 0.97)
	a.ambient_light_energy = 0.49
	a.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	a.glow_enabled = true
	a.glow_intensity = 0.35
	a.glow_strength = 0.9
	a.glow_bloom = 0.05
	a.glow_hdr_threshold = 1.1
	a.adjustment_enabled = true
	a.adjustment_contrast = 1.08
	var we := WorldEnvironment.new()
	we.environment = a
	root.add_child(we)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-40, -35, 0)
	sol.light_color = Color(1, 0.88, 0.75)
	sol.light_energy = 0.77
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 60.0
	root.add_child(sol)
	var piso := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(80, 80)
	piso.mesh = pm
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.36, 0.52, 0.27)
	mt.roughness = 1.0
	piso.material_override = mt
	root.add_child(piso)

func _initialize() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tomas.json"))
	luz()
	var n: Node3D = (load("res://modelo.glb") as PackedScene).instantiate()
	root.add_child(n)
	if d["gato"]:
		var g: Node3D = (load("res://gato.glb") as PackedScene).instantiate()
		var m := ShaderMaterial.new()
		m.shader = load("res://voxel.gdshader")
		for k in g.find_children("*", "MeshInstance3D", true, false): k.material_override = m
		g.position = Vector3(d["gato_x"], 0, d["gato_z"])
		root.add_child(g)
	var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	if ap: print("INFO clips: ", ", ".join(ap.get_animation_list()))
	var mats := {}
	for q in n.find_children("*", "MeshInstance3D", true, false):
		for i in q.mesh.get_surface_count():
			var mt = q.mesh.surface_get_material(i)
			if mt is StandardMaterial3D: mats[mt.resource_name] = mt
	for nom in mats:
		var mt: StandardMaterial3D = mats[nom]
		var c := mt.albedo_color
		var e := mt.emission * mt.emission_energy_multiplier
		print("INFO material %s: color (%d %d %d)%s" % [nom, c.r8, c.g8, c.b8, ("" if not mt.emission_enabled else "  brillo (%d %d %d)" % [e.r8, e.g8, e.b8])])
	var cam := Camera3D.new()
	cam.fov = 30
	root.add_child(cam)
	cam.current = true
	var k2 := 0
	for t in d["tomas"]:
		if ap and t["clip"] != "":
			var c: String = t["clip"]
			if not ap.has_animation(c): c = c.trim_suffix("_loop")
			if not ap.has_animation(c): print("INFO no existe el clip ", t["clip"])
			else:
				ap.play(c)
				ap.seek(t["t"], true)
				ap.pause()
		cam.look_at_from_position(Vector3(t["pos"][0], t["pos"][1], t["pos"][2]), Vector3(t["foco"][0], t["foco"][1], t["foco"][2]))
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://foto_%d.png" % k2)
		k2 += 1
	quit()
'''


def instala():
    if os.path.exists(BIN): return
    os.makedirs(BASE, exist_ok=True); z = os.path.join(BASE, 'godot.zip'); print('bajando', URL)
    subprocess.run(['curl', '-fsSL', '-o', z, URL], check=True)
    if hashlib.sha512(open(z, 'rb').read()).hexdigest() != SHA: os.remove(z); raise SystemExit('la suma del Godot bajado no calza: no se usa')
    with zipfile.ZipFile(z) as f: f.extract(NOM, BASE)
    os.chmod(BIN, 0o755); os.remove(z)


def fotos(modelo, salida, tomas, gato=True):
    """tomas: lista de (clip, segundo, giro, altura, distancia, foco_y)."""
    instala(); P = os.path.join(BASE, 'foto'); os.makedirs(P, exist_ok=True)
    for a in os.listdir(P):
        if a.startswith('foto_'): os.remove(os.path.join(P, a))
    open(os.path.join(P, 'project.godot'), 'w').write(PROYECTO); open(os.path.join(P, 'foto.gd'), 'w').write(GUION)
    shutil.copy(modelo, os.path.join(P, 'modelo.glb')); shutil.copy(os.path.join(RAIZ, 'arte3d/personajes/gato_maine_coon/quieto.glb'), os.path.join(P, 'gato.glb')); shutil.copy(os.path.join(RAIZ, 'juego3d/materiales/voxel.gdshader'), P)
    L = []
    for clip, t, g, al, dist, fy in tomas:
        g, al = math.radians(g), math.radians(al); f = (0.1, fy, 0.3)
        L.append(dict(clip=clip, t=t, foco=f, pos=(f[0] + dist*math.sin(g)*math.cos(al), f[1] + dist*math.sin(al), f[2] + dist*math.cos(g)*math.cos(al))))
    json.dump(dict(tomas=L, gato=gato, gato_x=1.9, gato_z=2.6), open(os.path.join(P, 'tomas.json'), 'w'))
    def corre(cmd, s=240):
        r = subprocess.run(cmd, cwd=P, capture_output=True, text=True, timeout=s); return (r.stdout + r.stderr).splitlines()
    ruido = ('leaked', 'still in use', 'never freed', 'PagedAllocator', 'V-Sync')
    for x in corre([BIN, '--headless', '--import']):
        if 'ERROR' in x and not any(q in x for q in ruido): print(x)
    for x in corre(['xvfb-run', '-a', '-s', '-screen 0 1280x720x24', BIN, '--rendering-method', 'gl_compatibility', '--rendering-driver', 'opengl3', '--audio-driver', 'Dummy', '--script', 'foto.gd']):
        if x.startswith('INFO'): print(x[5:])
        elif 'ERROR' in x and not any(q in x for q in ruido): print(x)
    ims = [Image.open(os.path.join(P, f'foto_{k}.png')).convert('RGB') for k in range(len(L))]; c = 1 if len(ims) == 1 else 2
    o = Image.new('RGB', (1280*c, 720*math.ceil(len(ims)/c)))
    for k, im in enumerate(ims): o.paste(im, ((k % c)*1280, (k//c)*720))
    o.save(salida, quality=90); print(salida)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    def toma(s):
        q = s.split(':'); return (q[0], float(q[1]), float(q[2]), float(q[3]), float(q[4]), float(q[5]) if len(q) > 5 else 2.0)
    fotos(a[0], a[1], [toma(x) for x in a[2:]] or [('Idle', .4, -35, 12, 12, 2.0), ('Idle', .4, -90, 8, 12, 2.0)], '--sin-gato' not in sys.argv)
