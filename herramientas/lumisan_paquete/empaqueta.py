"""Arma Lumisan_V10_Paquete.zip a partir del V9 descomprimido y de lo que hay en el repo.
    python3 herramientas/lumisan_paquete/empaqueta.py <carpeta del V9> <carpeta de salida>
Del V9 se copian, sin tocar, las reglas, los ataques, los sonidos y los programas que hacen las melodías."""
import hashlib, json, os, shutil, sys, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); V9, SAL = sys.argv[1], sys.argv[2]; P = os.path.join(SAL, 'Lumisan_V10_Paquete')
shutil.rmtree(P, ignore_errors=True); os.makedirs(P)
def pon(de, a): a = os.path.join(P, a); os.makedirs(os.path.dirname(a), exist_ok=True); shutil.copyfile(de, a)
for f, a in (('project.godot', 'project.godot'), ('cantos_demo.gd', 'cantos_demo.gd'), ('LEEME_LUMISAN_V10.md', 'LEEME_LUMISAN_V10.md'), ('LEEME_VFX.md', 'efectos/LEEME_VFX.md'), ('lumisan_song_vfx.gd', 'efectos/lumisan_song_vfx.gd'), ('pasto.gdshader', 'demo/pasto.gdshader'), ('test_zona.gd', 'pruebas/test_zona.gd'), ('test_cuerpo.gd', 'pruebas/test_cuerpo.gd'), ('huesos_v9.json', 'pruebas/huesos_v9.json')): pon(os.path.join(AQUI, f), a)
open(os.path.join(P, 'cantos_demo.tscn'), 'w').write('[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://cantos_demo.gd" id="1"]\n\n[node name="CantosDemo" type="Node3D"]\nscript = ExtResource("1")\n')
for c in ('habilidades', 'sonidos'):
    for f in sorted(os.listdir(os.path.join(V9, c))):
        if not f.endswith(('.import', '.uid')): pon(os.path.join(V9, c, f), f'{c}/{f}')
pon(os.path.join(V9, 'efectos/ataques_vfx.gd'), 'efectos/ataques_vfx.gd')
for f in ('test_tres_cantos.gd', 'test_ataques.gd', 'QA_cantos.json'): pon(os.path.join(V9, 'pruebas', f), 'pruebas/' + f)
L = os.path.join(RAIZ, 'juego3d/mascotas/lumisan')
for d, _, fs in os.walk(L):
    for f in fs:
        if f.endswith(('.import', '.uid')) or os.path.basename(d) == 'sonidos': continue
        pon(os.path.join(d, f), 'lumisan/' + os.path.relpath(os.path.join(d, f), L))
for n, r in (('gato', 'gato_maine_coon'), ('perro', 'perro_rottweiler')):
    pon(os.path.join(RAIZ, f'arte3d/personajes/{r}/quieto.glb'), f'demo/{n}.glb')
    for c in ('ojos', 'boca'): pon(os.path.join(RAIZ, f'arte3d/caras/{r}/vestida_{c}_0.glb'), f'demo/{n}_{c}.glb')
pon(os.path.join(RAIZ, 'juego3d/materiales/voxel.gdshader'), 'demo/voxel.gdshader')
for f in ('lumisan.py', 'lumisan_clips.py', 'lumisan_cantos.py', 'piel_suave.py', 'prismas.py'): pon(os.path.join(RAIZ, 'herramientas', f), 'fuentes/' + f)
for f in ('generar_cantos.py', 'manifest_cantos.json'): pon(os.path.join(V9, 'fuentes', f), 'fuentes/v9/' + f)
m = json.load(open(os.path.join(V9, 'manifest.json'))); m['asset'] = 'Lumisan_V10'
for c in m['clips']:
    if c['nombre'].startswith('canto_'): c['duracion'] = .9
json.dump(m, open(os.path.join(P, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    n = 0; z = os.path.join(SAL, 'Lumisan_V10_Paquete.zip'); os.path.exists(z) and os.remove(z)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as o:
        for d, _, fs in os.walk(P):
            for f in sorted(fs): r = os.path.join(d, f); o.write(r, os.path.relpath(r, SAL)); n += 1
    print(n, 'archivos', round(os.path.getsize(z)/1e6, 1), 'MB', hashlib.md5(open(z, 'rb').read()).hexdigest()[:8])
